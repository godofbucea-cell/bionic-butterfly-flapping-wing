from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from datetime import datetime, timedelta
from .. import models, schemas
from .project import ProjectService
from .design import DesignService
import numpy as np

class HomeService:
    def __init__(self):
        self.project_service = ProjectService()
        self.design_service = DesignService()

    def get_dashboard_data(self, db: Session, user_id: int) -> Dict[str, Any]:
        recent_projects = self._get_recent_projects(db, user_id)
        project_statistics = self._get_project_statistics(db, user_id)
        activity_summary = self._get_activity_summary(db, user_id)
        learning_resources = self._get_learning_resources(db, user_id)
        
        return {
            "recent_projects": recent_projects,
            "statistics": project_statistics,
            "activity": activity_summary,
            "learning": learning_resources,
            "quick_actions": self._get_quick_actions(user_id)
        }

    def _get_recent_projects(self, db: Session, user_id: int) -> List[Dict[str, Any]]:
        projects = (db.query(models.Project)
                   .filter(models.Project.owner_id == user_id)
                   .order_by(desc(models.Project.updated_at))
                   .limit(5)
                   .all())
        
        return [{
            "id": project.id,
            "title": project.title,
            "preview_image": self._generate_project_preview(project),
            "last_edited": project.updated_at,
            "status": project.status,
            "tags": self._extract_project_tags(project),
            "progress": self._calculate_project_progress(project),
            "collaborators": self._get_project_collaborators(db, project.id),
            "metrics": self._get_project_metrics(project)
        } for project in projects]

    def _get_project_statistics(self, db: Session, user_id: int) -> Dict[str, Any]:
        now = datetime.utcnow()
        thirty_days_ago = now - timedelta(days=30)
        
        total_projects = (db.query(func.count(models.Project.id))
                         .filter(models.Project.owner_id == user_id)
                         .scalar())
        
        active_projects = (db.query(func.count(models.Project.id))
                          .filter(models.Project.owner_id == user_id,
                                 models.Project.status == "active")
                          .scalar())
        
        completed_projects = (db.query(func.count(models.Project.id))
                            .filter(models.Project.owner_id == user_id,
                                   models.Project.status == "completed",
                                   models.Project.updated_at >= thirty_days_ago)
                            .scalar())
        
        project_types = (db.query(models.Project.type,
                                func.count(models.Project.id))
                        .filter(models.Project.owner_id == user_id)
                        .group_by(models.Project.type)
                        .all())
        
        return {
            "total_projects": total_projects,
            "active_projects": active_projects,
            "completed_last_30_days": completed_projects,
            "project_types": dict(project_types),
            "success_rate": self._calculate_success_rate(db, user_id),
            "efficiency_metrics": self._calculate_efficiency_metrics(db, user_id)
        }


    def _get_learning_resources(self, db: Session, user_id: int) -> List[Dict[str, Any]]:
        user_level = self._determine_user_level(db, user_id)
        recommended_tutorials = self._get_recommended_tutorials(user_level)
        
        return [{
            "id": tutorial["id"],
            "title": tutorial["title"],
            "description": tutorial["description"],
            "duration": tutorial["duration"],
            "difficulty": tutorial["difficulty"],
            "completion_rate": self._get_tutorial_completion_rate(db, tutorial["id"]),
            "prerequisites": tutorial["prerequisites"],
            "skills": tutorial["skills"],
            "resources": tutorial["resources"]
        } for tutorial in recommended_tutorials]

    def _generate_project_preview(self, project: models.Project) -> Dict[str, Any]:
        if not project.settings:
            return {"type": "default", "url": "default_preview.png"}
        
        try:
            geometry = self.design_service.calculate_wing_geometry(project.settings.dict())
            preview_data = {
                "type": "3d_model",
                "geometry": geometry,
                "view_settings": {
                    "camera_position": [1, 1, 1],
                    "target": [0, 0, 0],
                    "up": [0, 0, 1]
                }
            }
        except Exception:
            preview_data = {"type": "default", "url": "default_preview.png"}
        
        return preview_data

    def _extract_project_tags(self, project: models.Project) -> List[str]:
        tags = []
        if project.settings:
            settings = project.settings.dict()
            
            if settings.get("wing_span", 0) > 150:
                tags.append("大型翼展")
            
            if settings.get("reynolds_number", 0) < 50000:
                tags.append("低雷诺数")
            
            if settings.get("optimization_target") == "lift":
                tags.append("升力优化")
                
        return tags

    def _calculate_project_progress(self, project: models.Project) -> float:
        if not project.milestones:
            return 0.0
        
        completed = sum(1 for m in project.milestones if m.status == "completed")
        return completed / len(project.milestones) * 100

    def _get_project_collaborators(self, db: Session, 
                                 project_id: int) -> List[Dict[str, Any]]:
        collaborators = (db.query(models.ProjectCollaborator)
                        .filter(models.ProjectCollaborator.project_id == project_id)
                        .all())
        
        return [{
            "id": c.user.id,
            "name": c.user.username,
            "role": c.role,
            "avatar": c.user.avatar_url
        } for c in collaborators]

    def _get_project_metrics(self, project: models.Project) -> Dict[str, Any]:
        if not project.analyses:
            return {}
        
        latest_analysis = max(project.analyses, key=lambda x: x.created_at)
        return {
            "lift_to_drag_ratio": latest_analysis.results.get("lift_to_drag_ratio"),
            "efficiency": latest_analysis.results.get("efficiency"),
            "stability_margin": latest_analysis.results.get("stability_margin")
        }

    def _calculate_success_rate(self, db: Session, user_id: int) -> float:
        completed_projects = (db.query(func.count(models.Project.id))
                            .filter(models.Project.owner_id == user_id,
                                   models.Project.status == "completed")
                            .scalar())
        
        total_projects = (db.query(func.count(models.Project.id))
                         .filter(models.Project.owner_id == user_id)
                         .scalar())
        
        return (completed_projects / total_projects * 100) if total_projects > 0 else 0

    def _calculate_efficiency_metrics(self, db: Session, user_id: int) -> Dict[str, float]:
        projects = (db.query(models.Project)
                   .filter(models.Project.owner_id == user_id,
                          models.Project.status == "completed")
                   .all())
        
        if not projects:
            return {}
        
        avg_completion_time = sum((p.completed_at - p.created_at).days 
                                for p in projects) / len(projects)
        
        avg_iterations = sum(len(p.analyses) for p in projects) / len(projects)
        
        return {
            "average_completion_time": avg_completion_time,
            "average_iterations": avg_iterations,
            "optimization_success_rate": self._calculate_optimization_success_rate(projects)
        }

    def _determine_user_level(self, db: Session, user_id: int) -> str:
        completed_tutorials = (db.query(func.count(models.TutorialProgress.id))
                             .filter(models.TutorialProgress.user_id == user_id,
                                    models.TutorialProgress.completed == True)
                             .scalar())
        
        if completed_tutorials < 5:
            return "beginner"
        elif completed_tutorials < 15:
            return "intermediate"
        else:
            return "advanced"

    def _get_quick_actions(self, user_id: int) -> List[Dict[str, Any]]:
        return [
            {
                "id": "import_model",
                "title": "导入模型",
                "icon": "fas fa-file-import",
                "action": "import",
                "supported_formats": ["stl", "obj", "step"]
            },
            {
                "id": "upload_data",
                "title": "上传数据",
                "icon": "fas fa-cloud-upload-alt",
                "action": "upload",
                "supported_formats": ["csv", "xlsx", "json"]
            },
            {
                "id": "share_project",
                "title": "分享项目",
                "icon": "fas fa-share-alt",
                "action": "share",
                "sharing_options": ["link", "email", "export"]
            },
            {
                "id": "help_center",
                "title": "帮助中心",
                "icon": "fas fa-question-circle",
                "action": "help",
                "resources": ["documentation", "tutorials", "faq"]
            }
        ]

class SimulationService:
    def __init__(self):
        self.cfd_solver = CFDSolver()
        self.mesh_generator = MeshGenerator()
        self.flow_analyzer = FlowAnalyzer()
        
    def setup_simulation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        wind_speed = params.get("wind_speed", 10.0)
        attack_angle = params.get("attack_angle", 15.0)
        air_density = params.get("air_density", 1.225)
        temperature = params.get("temperature", 20.0)
        
        mesh = self.mesh_generator.generate_simulation_mesh(params)
        boundary_conditions = self._setup_boundary_conditions(params)
        solver_settings = self._configure_solver_settings(params)
        
        return {
            "mesh": mesh,
            "boundary_conditions": boundary_conditions,
            "solver_settings": solver_settings,
            "flow_conditions": {
                "wind_speed": wind_speed,
                "attack_angle": attack_angle,
                "air_density": air_density,
                "temperature": temperature,
                "reynolds_number": self._calculate_reynolds_number(wind_speed, params)
            }
        }

    def _setup_boundary_conditions(self, params: Dict[str, Any]) -> Dict[str, Any]:
        inlet_velocity = np.array([params["wind_speed"], 0, 0])
        inlet_turbulence = self._calculate_inlet_turbulence(params)
        wall_conditions = self._setup_wall_conditions(params)
        
        return {
            "inlet": {
                "type": "velocity_inlet",
                "velocity": inlet_velocity,
                "turbulence": inlet_turbulence
            },
            "outlet": {
                "type": "pressure_outlet",
                "pressure": 101325.0
            },
            "walls": wall_conditions,
            "symmetry": {
                "type": "symmetry",
                "location": "xz_plane"
            }
        }

    def _configure_solver_settings(self, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "time_stepping": {
                "type": "implicit",
                "dt": 0.001,
                "max_iterations": 1000
            },
            "convergence_criteria": {
                "residuals": {
                    "continuity": 1e-4,
                    "momentum": 1e-4,
                    "energy": 1e-6,
                    "turbulence": 1e-4
                },
                "monitors": self._setup_convergence_monitors(params)
            },
            "numerical_schemes": {
                "pressure_velocity_coupling": "SIMPLE",
                "spatial_discretization": {
                    "gradient": "least_squares",
                    "pressure": "second_order",
                    "momentum": "second_order_upwind",
                    "turbulence": "first_order_upwind"
                }
            }
        }

class TemplateService:
    def __init__(self):
        self.design_templates = self._initialize_design_templates()
        self.analysis_templates = self._initialize_analysis_templates()
        self.optimization_templates = self._initialize_optimization_templates()
        
    def get_template_recommendations(self, user_level: str, 
                                   project_history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        suitable_templates = self._filter_templates_by_level(user_level)
        ranked_templates = self._rank_templates(suitable_templates, project_history)
        
        return [{
            "id": template["id"],
            "name": template["name"],
            "description": template["description"],
            "complexity": template["complexity"],
            "estimated_time": template["estimated_time"],
            "success_rate": template["success_rate"],
            "required_skills": template["required_skills"],
            "learning_curve": self._calculate_learning_curve(template, user_level),
            "customization_options": template["customization_options"]
        } for template in ranked_templates[:5]]

    def _initialize_design_templates(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": "small_wingspan",
                "name": "小型翼展模板",
                "description": "适用于小型仿生蝴蝶设计",
                "complexity": "beginner",
                "parameters": {
                    "wing_span": 80.0,
                    "wing_chord": 40.0,
                    "attack_angle": 5.0,
                    "material": "nylon"
                }
            },
            {
                "id": "high_efficiency",
                "name": "高效能模板",
                "description": "优化升阻比的设计模板",
                "complexity": "advanced",
                "parameters": {
                    "wing_span": 150.0,
                    "wing_chord": 60.0,
                    "attack_angle": 8.0,
                    "material": "carbon_fiber"
                }
            }
        ]

    def _initialize_analysis_templates(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": "basic_aero",
                "name": "基础气动分析",
                "description": "简单的气动性能分析",
                "complexity": "beginner",
                "analysis_types": ["lift", "drag", "moment"],
                "solver_settings": {
                    "mesh_density": "coarse",
                    "time_steps": 100,
                    "convergence_criteria": 1e-4
                }
            },
            {
                "id": "advanced_aero",
                "name": "高级气动分析",
                "description": "详细的气动特性分析",
                "complexity": "advanced",
                "analysis_types": ["pressure_distribution", "vortex_analysis", "boundary_layer"],
                "solver_settings": {
                    "mesh_density": "fine",
                    "time_steps": 1000,
                    "convergence_criteria": 1e-6
                }
            }
        ]

    def _calculate_learning_curve(self, template: Dict[str, Any], 
                                user_level: str) -> Dict[str, Any]:
        base_difficulty = {
            "beginner": 1.0,
            "intermediate": 2.0,
            "advanced": 3.0
        }
        
        user_multiplier = {
            "beginner": 1.5,
            "intermediate": 1.0,
            "advanced": 0.8
        }
        
        difficulty_score = base_difficulty[template["complexity"]] * user_multiplier[user_level]
        
        return {
            "learning_time": difficulty_score * 10,  # hours
            "practice_projects": max(1, int(difficulty_score * 2)),
            "skill_gap": self._calculate_skill_gap(template, user_level),
            "recommended_path": self._generate_learning_path(template, user_level)
        }

    def _calculate_skill_gap(self, template: Dict[str, Any], 
                           user_level: str) -> Dict[str, float]:
        required_skills = template["required_skills"]
        user_skills = self._get_user_skill_levels(user_level)
        
        skill_gaps = {}
        for skill in required_skills:
            required_level = required_skills[skill]
            user_level = user_skills.get(skill, 0)
            skill_gaps[skill] = max(0, required_level - user_level)
            
        return skill_gaps

    def _generate_learning_path(self, template: Dict[str, Any], 
                              user_level: str) -> List[Dict[str, Any]]:
        skill_gaps = self._calculate_skill_gap(template, user_level)
        learning_path = []
        
        for skill, gap in skill_gaps.items():
            if gap > 0:
                learning_path.extend(self._get_learning_resources(skill, gap))
                
        return sorted(learning_path, key=lambda x: x["priority"])

    def _get_learning_resources(self, skill: str, gap: float) -> List[Dict[str, Any]]:
        resource_database = {
            "aerodynamics": [
                {
                    "type": "tutorial",
                    "title": "基础气动原理",
                    "difficulty": "beginner",
                    "duration": 60,
                    "priority": 1
                },
                {
                    "type": "interactive",
                    "title": "气动分析实践",
                    "difficulty": "intermediate",
                    "duration": 120,
                    "priority": 2
                }
            ],
            "structural": [
                {
                    "type": "tutorial",
                    "title": "结构设计基础",
                    "difficulty": "beginner",
                    "duration": 90,
                    "priority": 1
                },
                {
                    "type": "workshop",
                    "title": "高级结构优化",
                    "difficulty": "advanced",
                    "duration": 180,
                    "priority": 3
                }
            ]
        }
        
        return resource_database.get(skill, [])

    def _get_user_skill_levels(self, user_level: str) -> Dict[str, float]:
        skill_mappings = {
            "beginner": {
                "aerodynamics": 1.0,
                "structural": 1.0,
                "optimization": 0.5
            },
            "intermediate": {
                "aerodynamics": 2.0,
                "structural": 2.0,
                "optimization": 1.5
            },
            "advanced": {
                "aerodynamics": 3.0,
                "structural": 3.0,
                "optimization": 2.5
            }
        }
        
        return skill_mappings.get(user_level, {})

class OptimizationService:
    def __init__(self):
        self.optimizer = MultiObjectiveOptimizer()
        self.constraint_handler = ConstraintHandler()
        self.performance_evaluator = PerformanceEvaluator()
        
    def setup_optimization(self, params: Dict[str, Any]) -> Dict[str, Any]:
        lift_target = params.get("lift_coefficient", 1.5)
        drag_constraint = params.get("drag_constraint", 0.1)
        wingspan_limit = params.get("wingspan", 200)
        weight_limit = params.get("weight", 50)
        
        objectives = self._setup_optimization_objectives(lift_target)
        constraints = self._setup_optimization_constraints(
            drag_constraint, wingspan_limit, weight_limit)
        
        return {
            "objectives": objectives,
            "constraints": constraints,
            "design_variables": self._identify_design_variables(params),
            "optimization_settings": self._configure_optimizer_settings(params)
        }
        
    def _setup_optimization_objectives(self, lift_target: float) -> List[Dict[str, Any]]:
        return [
            {
                "type": "maximize",
                "metric": "lift_coefficient",
                "target": lift_target,
                "weight": 1.0,
                "scaling": "linear",
                "constraints": {
                    "min_value": 0.5,
                    "max_value": 2.0,
                    "gradient_limit": 0.1
                }
            },
            {
                "type": "minimize",
                "metric": "structural_weight",
                "weight": 0.8,
                "scaling": "logarithmic",
                "constraints": {
                    "min_value": 10.0,
                    "max_value": 100.0
                }
            },
            {
                "type": "maximize",
                "metric": "flight_efficiency",
                "weight": 0.6,
                "scaling": "exponential",
                "constraints": {
                    "min_value": 0.0,
                    "max_value": 1.0
                }
            }
        ]

    def _setup_optimization_constraints(self, drag_limit: float,
                                     wingspan_limit: float,
                                     weight_limit: float) -> List[Dict[str, Any]]:
        return [
            {
                "type": "inequality",
                "function": "drag_coefficient",
                "upper_bound": drag_limit,
                "tolerance": 0.01,
                "penalty_factor": 100.0
            },
            {
                "type": "inequality",
                "function": "wingspan",
                "upper_bound": wingspan_limit,
                "tolerance": 1.0,
                "penalty_factor": 50.0
            },
            {
                "type": "inequality",
                "function": "total_weight",
                "upper_bound": weight_limit,
                "tolerance": 0.5,
                "penalty_factor": 75.0
            },
            {
                "type": "equality",
                "function": "symmetry_constraint",
                "target": 0.0,
                "tolerance": 0.001,
                "penalty_factor": 200.0
            }
        ]

    def _identify_design_variables(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {
                "name": "chord_distribution",
                "type": "continuous",
                "dimension": 20,
                "bounds": [(20.0, 100.0)] * 20,
                "smoothness_constraint": 0.1
            },
            {
                "name": "thickness_distribution",
                "type": "continuous",
                "dimension": 20,
                "bounds": [(0.5, 5.0)] * 20,
                "smoothness_constraint": 0.05
            },
            {
                "name": "twist_distribution",
                "type": "continuous",
                "dimension": 20,
                "bounds": [(-5.0, 15.0)] * 20,
                "smoothness_constraint": 0.2
            },
            {
                "name": "material_properties",
                "type": "discrete",
                "options": [
                    "carbon_fiber",
                    "glass_fiber",
                    "kevlar",
                    "aluminum"
                ],
                "constraints": {
                    "compatibility": ["structural_requirements", "manufacturing_constraints"]
                }
            }
        ]

    def _configure_optimizer_settings(self, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "algorithm": {
                "type": "NSGA-II",
                "population_size": 100,
                "generations": 50,
                "crossover_probability": 0.85,
                "mutation_probability": 0.15,
                "selection_pressure": 2.0
            },
            "convergence_criteria": {
                "max_generations": 100,
                "fitness_tolerance": 1e-6,
                "constraint_tolerance": 1e-4,
                "diversity_metric": 0.01
            },
            "parallel_processing": {
                "enabled": True,
                "num_processes": 8,
                "batch_size": 10
            },
            "adaptive_sampling": {
                "enabled": True,
                "initial_samples": 20,
                "refinement_cycles": 5,
                "refinement_criteria": {
                    "type": "expected_improvement",
                    "threshold": 0.01
                }
            }
        }

    def _evaluate_optimization_results(self, results: Dict[str, Any]) -> Dict[str, Any]:
        pareto_front = self._extract_pareto_front(results["solutions"])
        sensitivity = self._calculate_sensitivity_metrics(results["history"])
        robustness = self._evaluate_design_robustness(pareto_front)
        
        return {
            "pareto_front": pareto_front,
            "sensitivity_analysis": sensitivity,
            "robustness_metrics": robustness,
            "convergence_history": self._analyze_convergence_history(results["history"]),
            "constraint_satisfaction": self._verify_constraints(results["solutions"]),
            "performance_improvements": self._calculate_improvements(
                results["initial_design"],
                results["final_design"]
            )
        }

    def _extract_pareto_front(self, solutions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        dominated = set()
        pareto_front = []
        
        for i, solution_i in enumerate(solutions):
            is_dominated = False
            for j, solution_j in enumerate(solutions):
                if i != j and self._dominates(solution_j, solution_i):
                    is_dominated = True
                    dominated.add(i)
                    break
            
            if not is_dominated:
                pareto_front.append(solution_i)
        
        return sorted(pareto_front, 
                     key=lambda x: x["objectives"]["lift_coefficient"],
                     reverse=True)

    def _dominates(self, solution_a: Dict[str, Any], 
                  solution_b: Dict[str, Any]) -> bool:
        objectives_a = solution_a["objectives"]
        objectives_b = solution_b["objectives"]
        
        at_least_one_better = False
        for key in objectives_a:
            if objectives_a[key] < objectives_b[key]:
                return False
            elif objectives_a[key] > objectives_b[key]:
                at_least_one_better = True
                
        return at_least_one_better

    def _calculate_sensitivity_metrics(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        parameter_variations = self._extract_parameter_variations(history)
        objective_variations = self._extract_objective_variations(history)
        
        sensitivity_matrix = np.zeros((len(parameter_variations), len(objective_variations)))
        
        for i, param in enumerate(parameter_variations):
            for j, obj in enumerate(objective_variations):
                sensitivity_matrix[i, j] = obj / param if param != 0 else 0
                
        return {
            "sensitivity_matrix": sensitivity_matrix,
            "critical_parameters": self._identify_critical_parameters(sensitivity_matrix),
            "robustness_indices": self._calculate_robustness_indices(sensitivity_matrix)
        }
