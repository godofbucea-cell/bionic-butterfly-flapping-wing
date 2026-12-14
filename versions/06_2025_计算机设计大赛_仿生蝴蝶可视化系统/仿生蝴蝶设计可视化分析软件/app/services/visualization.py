from typing import Dict, List, Any, Optional, Tuple
import numpy as np
from sqlalchemy.orm import Session
from .. import models
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from .analysis import AnalysisService

class VisualizationService:
    def __init__(self):
        self.analysis_service = AnalysisService()

    def generate_wing_visualization(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        wing_geometry = self._generate_wing_mesh(settings)
        stress_data = self._calculate_stress_distribution(settings)
        strain_data = self._calculate_strain_distribution(settings)
        
        return {
            "geometry": wing_geometry,
            "stress": stress_data,
            "strain": strain_data,
            "deformation": self._calculate_deformation(settings)
        }

    def generate_performance_plots(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        plots = {
            "lift_drag": self._create_lift_drag_plot(analysis_results),
            "pressure_distribution": self._create_pressure_distribution_plot(analysis_results),
            "velocity_field": self._create_velocity_field_plot(analysis_results),
            "energy_distribution": self._create_energy_distribution_plot(analysis_results)
        }
        return plots

    def generate_comparison_visualization(self, results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        comparison_data = {
            "performance_metrics": self._compare_performance_metrics(results_list),
            "geometry_comparison": self._compare_geometries(results_list),
            "stress_comparison": self._compare_stress_distributions(results_list)
        }
        return comparison_data

    def _generate_wing_mesh(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        span = settings["wing_span"]
        chord = settings["wing_chord"]

        x = np.linspace(0, span, 50)
        y = np.linspace(0, chord, 30)
        X, Y = np.meshgrid(x, y)
        
        # 计算翼型形状
        Z = self._calculate_airfoil_shape(X, Y, settings)
        
        return {
            "vertices": np.column_stack((X.flatten(), Y.flatten(), Z.flatten())).tolist(),
            "faces": self._generate_mesh_faces(X.shape),
            "normals": self._calculate_surface_normals(X, Y, Z)
        }

    def _calculate_stress_distribution(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        stress_tensor = self.analysis_service.analyze_structural_strength(settings)
        
        return {
            "von_mises": stress_tensor["stress_distribution"],
            "principal_stresses": stress_tensor["principal_stresses"],
            "max_stress_location": stress_tensor["critical_points"][0]["position"],
            "stress_concentration_factors": self._calculate_stress_concentration_factors(stress_tensor)
        }

    def _create_lift_drag_plot(self, results: Dict[str, Any]) -> Dict[str, Any]:
        fig = make_subplots(rows=2, cols=1, 
                          subplot_titles=('Lift Coefficient vs. Angle of Attack', 
                                        'Drag Coefficient vs. Angle of Attack'))
        
        angles = results["aoa_sweep"]
        cl = results["lift_coefficients"]
        cd = results["drag_coefficients"]
        
        fig.add_trace(go.Scatter(x=angles, y=cl, mode='lines+markers', 
                                name='Lift Coefficient'), row=1, col=1)
        fig.add_trace(go.Scatter(x=angles, y=cd, mode='lines+markers', 
                                name='Drag Coefficient'), row=2, col=1)
        
        return fig.to_dict()

    def _create_pressure_distribution_plot(self, results: Dict[str, Any]) -> Dict[str, Any]:
        fig = go.Figure(data=go.Contour(
            z=results["pressure_distribution"],
            colorscale='RdBu',
            contours=dict(
                start=-1000,
                end=1000,
                size=50
            )
        ))
        
        return fig.to_dict()

    def _create_velocity_field_plot(self, results: Dict[str, Any]) -> Dict[str, Any]:
        fig = go.Figure(data=go.Streamtube(
            x=results["velocity_field"]["x"],
            y=results["velocity_field"]["y"],
            z=results["velocity_field"]["z"],
            u=results["velocity_field"]["u"],
            v=results["velocity_field"]["v"],
            w=results["velocity_field"]["w"],
            colorscale='Viridis',
            showscale=True,
            maxdisplayed=1000
        ))
        
        return fig.to_dict()

    def _compare_performance_metrics(self, results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        metrics = ["lift_to_drag_ratio", "efficiency", "power_consumption"]
        comparison_data = {metric: [] for metric in metrics}
        
        for result in results_list:
            for metric in metrics:
                comparison_data[metric].append(result["performance"][metric])
        
        fig = go.Figure(data=[
            go.Bar(name=metric, x=[f"Design {i+1}" for i in range(len(results_list))],
                  y=comparison_data[metric])
            for metric in metrics
        ])
        
        return fig.to_dict()

    def _compare_geometries(self, results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        geometries = []
        for i, result in enumerate(results_list):
            geometry = self._generate_wing_mesh(result["settings"])
            geometry["name"] = f"Design {i+1}"
            geometries.append(geometry)
        
        return {
            "geometries": geometries,
            "differences": self._calculate_geometry_differences(geometries)
        }

    def _calculate_geometry_differences(self, geometries: List[Dict[str, Any]]) -> Dict[str, float]:
        differences = {}
        reference = geometries[0]
        
        for i, geometry in enumerate(geometries[1:], 1):
            diff = np.mean(np.abs(np.array(geometry["vertices"]) - 
                                np.array(reference["vertices"])))
            differences[f"design_{i}_vs_reference"] = float(diff)
        
        return differences

    def create_animation_data(self, simulation_results: Dict[str, Any]) -> Dict[str, Any]:
        frames = []
        for t, pos, orient, deform in zip(simulation_results["time"],
                                        simulation_results["positions"],
                                        simulation_results["orientations"],
                                        simulation_results["deformations"]):
            frame = {
                "time": t,
                "position": pos,
                "orientation": orient,
                "deformation": deform,
                "forces": self._interpolate_forces(t, simulation_results)
            }
            frames.append(frame)
        
        return {
            "frames": frames,
            "duration": simulation_results["time"][-1],
            "frame_rate": len(frames) / simulation_results["time"][-1]
        }

    def _interpolate_forces(self, t: float, results: Dict[str, Any]) -> Dict[str, float]:
        aero_force = np.interp(t, results["time"], results["aerodynamic_forces"])
        inertial_force = np.interp(t, results["time"], results["inertial_forces"])
        
        return {
            "aerodynamic": float(aero_force),
            "inertial": float(inertial_force),
            "total": float(aero_force + inertial_force)
        } 

class BiomimeticVisualizationService:
    def __init__(self):
        self.data_processor = DataProcessor()
        self.plot_generator = PlotGenerator()
        self.optimization_visualizer = OptimizationVisualizer()
        
    def generate_optimization_visualization(self, params: Dict[str, Any]) -> Dict[str, Any]:
        wing_params = {
            "wing_length_ratio": params.get("wing_length_ratio", 1.0),
            "wing_area_ratio": params.get("wing_area_ratio", 1.0),
            "flapping_frequency": params.get("flapping_frequency", 25),
            "flapping_amplitude": params.get("flapping_amplitude", 60)
        }
        
        optimization_metrics = {
            "lift_force": self._calculate_lift_metrics(wing_params),
            "efficiency": self._calculate_efficiency_metrics(wing_params),
            "stability": self._calculate_stability_metrics(wing_params),
            "maneuverability": self._calculate_maneuverability_metrics(wing_params),
            "durability": self._calculate_durability_metrics(wing_params)
        }
        
        visualization_data = {
            "radar_chart": self._generate_performance_radar_chart(optimization_metrics),
            "optimization_progress": self._generate_optimization_progress_chart(params),
            "parameter_correlation": self._generate_parameter_correlation_matrix(params),
            "sensitivity_analysis": self._generate_sensitivity_analysis_plots(params)
        }
        
        return {
            "parameters": wing_params,
            "metrics": optimization_metrics,
            "visualizations": visualization_data,
            "analysis_summary": self._generate_analysis_summary(optimization_metrics)
        }

    def _calculate_lift_metrics(self, params: Dict[str, float]) -> Dict[str, float]:
        base_lift = self._calculate_base_lift_coefficient(params)
        induced_lift = self._calculate_induced_lift(params)
        unsteady_effects = self._calculate_unsteady_effects(params)
        
        total_lift = base_lift + induced_lift + unsteady_effects
        
        return {
            "base_lift": base_lift,
            "induced_lift": induced_lift,
            "unsteady_effects": unsteady_effects,
            "total_lift": total_lift,
            "lift_efficiency": total_lift / (params["flapping_frequency"] * params["flapping_amplitude"])
        }

    def _calculate_efficiency_metrics(self, params: Dict[str, float]) -> Dict[str, float]:
        power_input = self._calculate_power_input(params)
        useful_power = self._calculate_useful_power(params)
        power_losses = self._calculate_power_losses(params)
        
        system_efficiency = useful_power / power_input if power_input > 0 else 0
        
        return {
            "power_input": power_input,
            "useful_power": useful_power,
            "power_losses": power_losses,
            "system_efficiency": system_efficiency,
            "energy_utilization": 1 - power_losses / power_input if power_input > 0 else 0
        }

    def _generate_performance_radar_chart(self, metrics: Dict[str, Dict[str, float]]) -> Dict[str, Any]:
        categories = ["升力", "效率", "稳定性", "机动性", "耐久性"]
        current_values = [
            metrics["lift_force"]["total_lift"],
            metrics["efficiency"]["system_efficiency"],
            metrics["stability"]["overall_stability"],
            metrics["maneuverability"]["agility_index"],
            metrics["durability"]["lifetime_estimate"]
        ]
        
        optimized_values = [v * 1.2 for v in current_values]
        
        return {
            "categories": categories,
            "current_values": current_values,
            "optimized_values": optimized_values,
            "chart_config": self._get_radar_chart_config()
        }

    def _generate_optimization_progress_chart(self, params: Dict[str, Any]) -> Dict[str, Any]:
        iterations = range(100)
        objective_values = [self._calculate_objective_value(params, i) for i in iterations]
        constraint_violations = [self._calculate_constraint_violations(params, i) for i in iterations]
        
        return {
            "iterations": list(iterations),
            "objective_values": objective_values,
            "constraint_violations": constraint_violations,
            "convergence_points": self._identify_convergence_points(objective_values),
            "chart_config": self._get_progress_chart_config()
        }

    def _generate_parameter_correlation_matrix(self, params: Dict[str, Any]) -> Dict[str, Any]:
        parameter_names = ["翼展比", "翼面积比", "扑动频率", "扑动幅度"]
        correlation_matrix = np.zeros((len(parameter_names), len(parameter_names)))
        
        for i, param1 in enumerate(parameter_names):
            for j, param2 in enumerate(parameter_names):
                correlation_matrix[i,j] = self._calculate_parameter_correlation(
                    params, param1, param2)
                
        return {
            "parameter_names": parameter_names,
            "correlation_matrix": correlation_matrix.tolist(),
            "significance_levels": self._calculate_correlation_significance(correlation_matrix),
            "visualization_config": self._get_correlation_matrix_config()
        }

    def _generate_sensitivity_analysis_plots(self, params: Dict[str, Any]) -> Dict[str, Any]:
        parameter_ranges = self._define_parameter_ranges(params)
        sensitivity_results = self._calculate_sensitivity_indices(params, parameter_ranges)
        
        return {
            "local_sensitivity": self._generate_local_sensitivity_plot(sensitivity_results),
            "global_sensitivity": self._generate_global_sensitivity_plot(sensitivity_results),
            "interaction_effects": self._generate_interaction_plot(sensitivity_results),
            "visualization_config": self._get_sensitivity_plot_config()
        }

    def _calculate_objective_value(self, params: Dict[str, Any], 
                                iteration: int) -> float:
        base_value = 60.0
        improvement = 30.0 * (1 - np.exp(-iteration / 20))
        noise = np.random.normal(0, 2)
        
        return base_value + improvement + noise

    def _calculate_constraint_violations(self, params: Dict[str, Any], 
                                     iteration: int) -> float:
        base_violation = 0.5
        decay = np.exp(-iteration / 15)
        noise = np.random.normal(0, 0.1)
        
        return max(0, base_violation * decay + noise)

    def _identify_convergence_points(self, objective_values: List[float]) -> List[Dict[str, Any]]:
        convergence_points = []
        window_size = 5
        
        for i in range(window_size, len(objective_values)):
            window = objective_values[i-window_size:i]
            if self._is_convergence_point(window):
                convergence_points.append({
                    "iteration": i,
                    "value": objective_values[i],
                    "stability": self._calculate_convergence_stability(window)
                })
                
        return convergence_points

    def _calculate_parameter_correlation(self, params: Dict[str, Any],
                                     param1: str, param2: str) -> float:
        samples = self._generate_parameter_samples(params, param1, param2)
        performance_metrics = self._calculate_performance_metrics(samples)
        
        return np.corrcoef(samples[param1], samples[param2])[0,1]

    def _calculate_correlation_significance(self, correlation_matrix: np.ndarray) -> np.ndarray:
        n_samples = 100
        significance_matrix = np.zeros_like(correlation_matrix)
        
        for i in range(correlation_matrix.shape[0]):
            for j in range(correlation_matrix.shape[1]):
                significance_matrix[i,j] = self._calculate_p_value(
                    correlation_matrix[i,j], n_samples)
                
        return significance_matrix

    def _define_parameter_ranges(self, params: Dict[str, Any]) -> Dict[str, Tuple[float, float]]:
        return {
            "wing_length_ratio": (0.5, 1.5),
            "wing_area_ratio": (0.5, 1.5),
            "flapping_frequency": (15, 35),
            "flapping_amplitude": (40, 80)
        }

    def _calculate_sensitivity_indices(self, params: Dict[str, Any],
                                   ranges: Dict[str, Tuple[float, float]]) -> Dict[str, Any]:
        first_order_indices = self._calculate_first_order_indices(params, ranges)
        total_indices = self._calculate_total_indices(params, ranges)
        interaction_indices = self._calculate_interaction_indices(params, ranges)
        
        return {
            "first_order": first_order_indices,
            "total": total_indices,
            "interaction": interaction_indices,
            "ranking": self._rank_parameters_by_sensitivity(first_order_indices)
        }

    def _generate_local_sensitivity_plot(self, sensitivity_results: Dict[str, Any]) -> Dict[str, Any]:
        parameter_names = list(sensitivity_results["first_order"].keys())
        sensitivity_values = [sensitivity_results["first_order"][param] 
                            for param in parameter_names]
        
        return {
            "type": "bar",
            "data": {
                "labels": parameter_names,
                "values": sensitivity_values
            },
            "layout": self._get_local_sensitivity_plot_layout()
        }

    def _generate_global_sensitivity_plot(self, sensitivity_results: Dict[str, Any]) -> Dict[str, Any]:
        parameter_names = list(sensitivity_results["total"].keys())
        total_effects = [sensitivity_results["total"][param] 
                        for param in parameter_names]
        
        return {
            "type": "radar",
            "data": {
                "labels": parameter_names,
                "values": total_effects
            },
            "layout": self._get_global_sensitivity_plot_layout()
        }

    def _generate_interaction_plot(self, sensitivity_results: Dict[str, Any]) -> Dict[str, Any]:
        interaction_matrix = np.array([[sensitivity_results["interaction"][p1][p2] 
                                      for p2 in sensitivity_results["interaction"]]
                                     for p1 in sensitivity_results["interaction"]])
        
        return {
            "type": "heatmap",
            "data": {
                "matrix": interaction_matrix.tolist(),
                "x_labels": list(sensitivity_results["interaction"].keys()),
                "y_labels": list(sensitivity_results["interaction"].keys())
            },
            "layout": self._get_interaction_plot_layout()
        }

    def _get_radar_chart_config(self) -> Dict[str, Any]:
        return {
            "polar": {
                "radialaxis": {
                    "visible": True,
                    "range": [0, 1]
                }
            },
            "showlegend": True
        }

    def _get_progress_chart_config(self) -> Dict[str, Any]:
        return {
            "xaxis": {
                "title": "迭代次数",
                "showgrid": True
            },
            "yaxis": {
                "title": "优化目标值",
                "showgrid": True
            },
            "showlegend": True
        }

    def _get_correlation_matrix_config(self) -> Dict[str, Any]:
        return {
            "colorscale": "RdBu",
            "zmin": -1,
            "zmax": 1,
            "showscale": True
        }

    def _get_sensitivity_plot_config(self) -> Dict[str, Any]:
        return {
            "barmode": "group",
            "xaxis": {
                "title": "参数",
                "tickangle": 45
            },
            "yaxis": {
                "title": "敏感度指数",
                "range": [0, 1]
            }
        }

class FlightPerformanceVisualizationService:
    def __init__(self):
        self.performance_analyzer = PerformanceAnalyzer()
        self.chart_generator = ChartGenerator()
        self.data_formatter = DataFormatter()
        
    def generate_performance_visualization(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        lift_data = {
            "lift_coefficient": analysis_data.get("lift_coefficient", 1.8),
            "drag_coefficient": analysis_data.get("drag_coefficient", 0.24),
            "lift_to_drag_ratio": analysis_data.get("lift_to_drag_ratio", 7.5),
            "angle_range": range(0, 35, 5)
        }
        
        performance_curves = self._generate_performance_curves(lift_data)
        efficiency_analysis = self._analyze_efficiency_metrics(lift_data)
        
        return {
            "curves": performance_curves,
            "metrics": efficiency_analysis,
            "visualizations": {
                "lift_drag_plot": self._create_lift_drag_plot(performance_curves),
                "efficiency_plot": self._create_efficiency_plot(efficiency_analysis),
                "performance_summary": self._create_performance_summary(lift_data)
            }
        }

    def _generate_performance_curves(self, data: Dict[str, Any]) -> Dict[str, Any]:
        angles = list(data["angle_range"])
        lift_coefficients = []
        drag_coefficients = []
        
        base_lift = data["lift_coefficient"]
        base_drag = data["drag_coefficient"]
        
        for angle in angles:
            lift_coeff = self._calculate_lift_coefficient(base_lift, angle)
            drag_coeff = self._calculate_drag_coefficient(base_drag, angle)
            
            lift_coefficients.append(lift_coeff)
            drag_coefficients.append(drag_coeff)
        
        return {
            "angles": angles,
            "lift_coefficients": lift_coefficients,
            "drag_coefficients": drag_coefficients,
            "lift_drag_ratios": [l/d if d != 0 else float('inf') 
                               for l, d in zip(lift_coefficients, drag_coefficients)]
        }

    def _calculate_lift_coefficient(self, base_lift: float, angle: float) -> float:
        angle_rad = np.radians(angle)
        return base_lift * (1 + np.sin(angle_rad) * np.cos(angle_rad))

    def _calculate_drag_coefficient(self, base_drag: float, angle: float) -> float:
        angle_rad = np.radians(angle)
        return base_drag * (1 + np.sin(angle_rad)**2)

    def _analyze_efficiency_metrics(self, data: Dict[str, Any]) -> Dict[str, Any]:
        curves = self._generate_performance_curves(data)
        
        max_lift_drag_ratio = max(curves["lift_drag_ratios"])
        optimal_angle = curves["angles"][curves["lift_drag_ratios"].index(max_lift_drag_ratio)]
        
        return {
            "max_lift_drag_ratio": max_lift_drag_ratio,
            "optimal_angle": optimal_angle,
            "lift_coefficient_range": (min(curves["lift_coefficients"]), 
                                     max(curves["lift_coefficients"])),
            "drag_coefficient_range": (min(curves["drag_coefficients"]), 
                                     max(curves["drag_coefficients"])),
            "efficiency_metrics": self._calculate_efficiency_metrics(curves)
        }

    def _create_lift_drag_plot(self, curves: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "type": "multi_line",
            "data": {
                "x": curves["angles"],
                "y1": curves["lift_coefficients"],
                "y2": curves["drag_coefficients"],
                "series_names": ["升力系数", "阻力系数"]
            },
            "layout": {
                "title": "飞行性能评估",
                "xaxis": {
                    "title": "攻角 (°)",
                    "range": [0, 30],
                    "dtick": 5
                },
                "yaxis": {
                    "title": "系数值",
                    "range": [0, 2.0],
                    "dtick": 0.2
                },
                "showlegend": True,
                "grid": {
                    "rows": 1,
                    "columns": 1,
                    "pattern": "independent"
                }
            },
            "config": self._get_plot_config()
        }

    def _create_efficiency_plot(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "type": "scatter",
            "data": {
                "x": analysis["efficiency_metrics"]["operating_points"],
                "y": analysis["efficiency_metrics"]["efficiency_values"],
                "mode": "lines+markers",
                "name": "效率曲线"
            },
            "layout": {
                "title": "效率分析",
                "xaxis": {
                    "title": "工作点",
                    "showgrid": True
                },
                "yaxis": {
                    "title": "效率",
                    "range": [0, 1],
                    "dtick": 0.1
                }
            }
        }

    def _create_performance_summary(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "metrics": {
                "lift_coefficient": {
                    "value": data["lift_coefficient"],
                    "unit": "-",
                    "description": "最大升力系数"
                },
                "drag_coefficient": {
                    "value": data["drag_coefficient"],
                    "unit": "-",
                    "description": "最小阻力系数"
                },
                "lift_drag_ratio": {
                    "value": data["lift_to_drag_ratio"],
                    "unit": "-",
                    "description": "升阻比"
                }
            },
            "analysis": {
                "performance_rating": self._calculate_performance_rating(data),
                "efficiency_score": self._calculate_efficiency_score(data),
                "optimization_potential": self._evaluate_optimization_potential(data)
            }
        }

    def _calculate_efficiency_metrics(self, curves: Dict[str, Any]) -> Dict[str, Any]:
        operating_points = np.linspace(0, 1, 100)
        efficiency_values = []
        
        for point in operating_points:
            efficiency = self._calculate_point_efficiency(curves, point)
            efficiency_values.append(efficiency)
            
        return {
            "operating_points": operating_points.tolist(),
            "efficiency_values": efficiency_values,
            "average_efficiency": np.mean(efficiency_values),
            "peak_efficiency": max(efficiency_values),
            "efficiency_stability": np.std(efficiency_values)
        }

    def _calculate_point_efficiency(self, curves: Dict[str, Any], 
                                 operating_point: float) -> float:
        idx = int(operating_point * (len(curves["angles"]) - 1))
        lift = curves["lift_coefficients"][idx]
        drag = curves["drag_coefficients"][idx]
        
        return lift / (drag + 1e-6) 

    def _calculate_performance_rating(self, data: Dict[str, Any]) -> Dict[str, float]:
        lift_rating = self._rate_lift_performance(data["lift_coefficient"])
        drag_rating = self._rate_drag_performance(data["drag_coefficient"])
        efficiency_rating = self._rate_efficiency(data["lift_to_drag_ratio"])
        
        return {
            "lift_rating": lift_rating,
            "drag_rating": drag_rating,
            "efficiency_rating": efficiency_rating,
            "overall_rating": (lift_rating + drag_rating + efficiency_rating) / 3
        }


    def _calculate_efficiency_score(self, data: Dict[str, Any]) -> Dict[str, float]:
        return {
            "aerodynamic_efficiency": data["lift_to_drag_ratio"] / 10.0,
            "power_efficiency": 1.0 - data["drag_coefficient"],
            "overall_efficiency": (data["lift_to_drag_ratio"] / 10.0 + 
                                 (1.0 - data["drag_coefficient"])) / 2
        }

    def _evaluate_optimization_potential(self, data: Dict[str, Any]) -> Dict[str, Any]:
        theoretical_max_ld = 10.0
        current_ld = data["lift_to_drag_ratio"]
        
        improvement_potential = (theoretical_max_ld - current_ld) / theoretical_max_ld
        
        return {
            "improvement_potential": improvement_potential,
            "recommended_focus": self._identify_optimization_focus(data),
            "expected_gains": self._estimate_performance_gains(data)
        }

    def _identify_optimization_focus(self, data: Dict[str, Any]) -> List[str]:
        focus_areas = []
        
        if data["lift_coefficient"] < 1.5:
            focus_areas.append("升力优化")
        if data["drag_coefficient"] > 0.2:
            focus_areas.append("阻力减小")
        if data["lift_to_drag_ratio"] < 7.0:
            focus_areas.append("效率提升")
            
        return focus_areas

    def _estimate_performance_gains(self, data: Dict[str, Any]) -> Dict[str, float]:
        return {
            "lift_improvement": max(0, (1.8 - data["lift_coefficient"]) / 1.8),
            "drag_reduction": max(0, (data["drag_coefficient"] - 0.15) / data["drag_coefficient"]),
            "efficiency_gain": max(0, (8.0 - data["lift_to_drag_ratio"]) / 8.0)
        }

    def _get_plot_config(self) -> Dict[str, Any]:
        return {
            "responsive": True,
            "displayModeBar": True,
            "modeBarButtonsToRemove": ["lasso2d", "select2d"],
            "displaylogo": False,
            "toImageButtonOptions": {
                "format": "png",
                "filename": "flight_performance",
                "height": 800,
                "width": 1200,
                "scale": 2
            }
        }

class StructuralVisualizationService:
    def __init__(self):
        self.stress_analyzer = StressAnalyzer()
        self.mesh_generator = MeshGenerator()
        self.contour_plotter = ContourPlotter()
        
    def generate_structural_visualization(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        load_cases = {
            "aerodynamic_load": analysis_data.get("aerodynamic_load", True),
            "inertial_load": analysis_data.get("inertial_load", True),
            "gravity_load": analysis_data.get("gravity_load", True)
        }
        
        material_properties = {
            "elastic_modulus": analysis_data.get("elastic_modulus", 2.5),
            "poisson_ratio": analysis_data.get("poisson_ratio", 0.3)
        }
        
        stress_results = self._calculate_stress_distribution(load_cases, material_properties)
        visualization_data = self._generate_visualization_data(stress_results)
        
        return {
            "stress_distribution": visualization_data["stress_contours"],
            "critical_regions": visualization_data["critical_points"],
            "deformation": visualization_data["deformation_plot"],
            "analysis_summary": self._generate_analysis_summary(stress_results)
        }

    def _calculate_stress_distribution(self, loads: Dict[str, bool], 
                                    material: Dict[str, float]) -> Dict[str, Any]:
        mesh = self.mesh_generator.generate_analysis_mesh()
        stress_tensor = self.stress_analyzer.calculate_stress_field(mesh, loads, material)
        
        von_mises = self._calculate_von_mises_stress(stress_tensor)
        principal_stresses = self._calculate_principal_stresses(stress_tensor)
        
        return {
            "stress_tensor": stress_tensor,
            "von_mises": von_mises,
            "principal_stresses": principal_stresses,
            "max_stress": np.max(von_mises),
            "critical_points": self._identify_critical_points(von_mises, mesh)
        }

    def _generate_visualization_data(self, results: Dict[str, Any]) -> Dict[str, Any]:
        stress_contours = self._generate_stress_contours(results["von_mises"])
        critical_points = self._highlight_critical_regions(results["critical_points"])
        deformation_plot = self._create_deformation_plot(results["stress_tensor"])
        
        return {
            "stress_contours": {
                "data": stress_contours,
                "colormap": self._get_stress_colormap(),
                "scale": self._calculate_stress_scale(results["von_mises"])
            },
            "critical_points": critical_points,
            "deformation_plot": deformation_plot
        }

    def _generate_stress_contours(self, von_mises: np.ndarray) -> Dict[str, Any]:
        contour_levels = np.linspace(np.min(von_mises), np.max(von_mises), 20)
        contour_data = self.contour_plotter.generate_contours(von_mises, contour_levels)
        
        return {
            "levels": contour_levels.tolist(),
            "contours": contour_data,
            "min_stress": float(np.min(von_mises)),
            "max_stress": float(np.max(von_mises)),
            "average_stress": float(np.mean(von_mises))
        }

    def _highlight_critical_regions(self, critical_points: List[Dict[str, Any]]) -> Dict[str, Any]:
        highlighted_regions = []
        for point in critical_points:
            region = {
                "position": point["position"],
                "stress_value": point["stress"],
                "severity": self._calculate_severity_level(point["stress"]),
                "radius": self._calculate_highlight_radius(point["stress"]),
                "color": self._get_severity_color(point["stress"])
            }
            highlighted_regions.append(region)
            
        return {
            "regions": highlighted_regions,
            "count": len(highlighted_regions),
            "max_severity": max(r["severity"] for r in highlighted_regions)
        }

    def _create_deformation_plot(self, stress_tensor: np.ndarray) -> Dict[str, Any]:
        deformation = self._calculate_deformation_field(stress_tensor)
        scale_factor = self._calculate_deformation_scale(deformation)
        
        return {
            "deformation_field": deformation,
            "scale_factor": scale_factor,
            "max_deformation": float(np.max(np.abs(deformation))),
            "visualization_params": self._get_deformation_visualization_params()
        }

    def _calculate_von_mises_stress(self, stress_tensor: np.ndarray) -> np.ndarray:
        sxx = stress_tensor[..., 0, 0]
        syy = stress_tensor[..., 1, 1]
        szz = stress_tensor[..., 2, 2]
        sxy = stress_tensor[..., 0, 1]
        syz = stress_tensor[..., 1, 2]
        szx = stress_tensor[..., 2, 0]
        
        von_mises = np.sqrt(0.5 * ((sxx - syy)**2 + (syy - szz)**2 + (szz - sxx)**2 + 
                                  6 * (sxy**2 + syz**2 + szx**2)))
        return von_mises

    def _calculate_principal_stresses(self, stress_tensor: np.ndarray) -> np.ndarray:
        eigenvalues = np.linalg.eigvals(stress_tensor.reshape(-1, 3, 3))
        return eigenvalues.reshape(stress_tensor.shape[:-2] + (3,))

    def _identify_critical_points(self, von_mises: np.ndarray, 
                               mesh: Dict[str, Any]) -> List[Dict[str, Any]]:
        threshold = 0.8 * np.max(von_mises)
        critical_indices = np.where(von_mises > threshold)
        
        critical_points = []
        for idx in zip(*critical_indices):
            point = {
                "position": tuple(mesh["vertices"][idx]),
                "stress": float(von_mises[idx]),
                "element_id": self._find_element_id(idx, mesh),
                "severity_level": self._calculate_severity_level(von_mises[idx])
            }
            critical_points.append(point)
            
        return sorted(critical_points, key=lambda x: x["stress"], reverse=True)

    def _calculate_severity_level(self, stress: float) -> float:
        yield_stress = 250.0  # MPa
        return min(stress / yield_stress, 1.0)

    def _calculate_highlight_radius(self, stress: float) -> float:
        base_radius = 0.05
        severity = self._calculate_severity_level(stress)
        return base_radius * (1 + severity)

    def _get_severity_color(self, stress: float) -> Tuple[int, int, int]:
        severity = self._calculate_severity_level(stress)
        
        red = int(255 * severity)
        green = int(255 * (1 - severity))
        blue = 0
        
        return (red, green, blue)

    def _calculate_deformation_field(self, stress_tensor: np.ndarray) -> np.ndarray:
        strain_tensor = self._calculate_strain_tensor(stress_tensor)
        return self._calculate_displacement_field(strain_tensor)

    def _calculate_strain_tensor(self, stress_tensor: np.ndarray) -> np.ndarray:
        E = 2.5e9  # Pa
        nu = 0.3
        
        compliance_matrix = np.array([
            [1/E, -nu/E, -nu/E, 0, 0, 0],
            [-nu/E, 1/E, -nu/E, 0, 0, 0],
            [-nu/E, -nu/E, 1/E, 0, 0, 0],
            [0, 0, 0, 2*(1+nu)/E, 0, 0],
            [0, 0, 0, 0, 2*(1+nu)/E, 0],
            [0, 0, 0, 0, 0, 2*(1+nu)/E]
        ])
        
        stress_voigt = self._convert_tensor_to_voigt(stress_tensor)
        strain_voigt = np.einsum('ij,...j->...i', compliance_matrix, stress_voigt)
        
        return self._convert_voigt_to_tensor(strain_voigt)

    def _convert_tensor_to_voigt(self, tensor: np.ndarray) -> np.ndarray:
        return np.stack([
            tensor[..., 0, 0],
            tensor[..., 1, 1],
            tensor[..., 2, 2],
            2 * tensor[..., 1, 2],
            2 * tensor[..., 0, 2],
            2 * tensor[..., 0, 1]
        ], axis=-1)

    def _convert_voigt_to_tensor(self, voigt: np.ndarray) -> np.ndarray:
        tensor = np.zeros(voigt.shape[:-1] + (3, 3))
        tensor[..., 0, 0] = voigt[..., 0]
        tensor[..., 1, 1] = voigt[..., 1]
        tensor[..., 2, 2] = voigt[..., 2]
        tensor[..., 1, 2] = tensor[..., 2, 1] = voigt[..., 3] / 2
        tensor[..., 0, 2] = tensor[..., 2, 0] = voigt[..., 4] / 2
        tensor[..., 0, 1] = tensor[..., 1, 0] = voigt[..., 5] / 2
        return tensor

    def _calculate_displacement_field(self, strain_tensor: np.ndarray) -> np.ndarray:
        shape = strain_tensor.shape[:-2]
        displacement = np.zeros(shape + (3,))
        
        for i in range(3):
            displacement[..., i] = np.cumsum(strain_tensor[..., i, i], axis=i)
            
        return displacement

    def _calculate_deformation_scale(self, deformation: np.ndarray) -> float:
        max_deformation = np.max(np.abs(deformation))
        return 0.1 / max_deformation if max_deformation > 0 else 1.0

    def _get_deformation_visualization_params(self) -> Dict[str, Any]:
        return {
            "arrow_scale": 1.0,
            "arrow_width": 0.1,
            "colormap": "viridis",
            "opacity": 0.8,
            "show_undeformed": True
        }

    def _get_stress_colormap(self) -> Dict[str, Any]:
        return {
            "name": "RdYlBu_r",
            "min_color": [0, 0, 255],
            "max_color": [255, 0, 0],
            "num_colors": 256,
            "opacity": 0.8
        }

    def _calculate_stress_scale(self, von_mises: np.ndarray) -> Dict[str, float]:
        return {
            "min_value": float(np.min(von_mises)),
            "max_value": float(np.max(von_mises)),
            "tick_interval": float((np.max(von_mises) - np.min(von_mises)) / 10)
        }

    def _generate_analysis_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        max_stress = results["max_stress"]
        critical_points = results["critical_points"]
        
        return {
            "max_stress_value": float(max_stress),
            "critical_point_count": len(critical_points),
            "stress_distribution": self._analyze_stress_distribution(results["von_mises"]),
            "safety_factor": self._calculate_safety_factor(max_stress),
            "recommendations": self._generate_recommendations(results)
        }

    def _analyze_stress_distribution(self, von_mises: np.ndarray) -> Dict[str, float]:
        return {
            "mean": float(np.mean(von_mises)),
            "std": float(np.std(von_mises)),
            "percentile_95": float(np.percentile(von_mises, 95)),
            "skewness": float(self._calculate_skewness(von_mises))
        }

    def _calculate_skewness(self, data: np.ndarray) -> float:
        mean = np.mean(data)
        std = np.std(data)
        return np.mean(((data - mean) / std) ** 3) if std > 0 else 0.0

    def _calculate_safety_factor(self, max_stress: float) -> float:
        yield_stress = 250.0  # MPa
        return yield_stress / max_stress if max_stress > 0 else float('inf')

    def _generate_recommendations(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        recommendations = []
        safety_factor = self._calculate_safety_factor(results["max_stress"])
        
        if safety_factor < 1.5:
            recommendations.append({
                "type": "structural_reinforcement",
                "priority": "high",
                "description": "增加关键区域强度",
                "expected_improvement": "提高安全系数至1.5以上"
            })
            
        if len(results["critical_points"]) > 3:
            recommendations.append({
                "type": "stress_distribution",
                "priority": "medium",
                "description": "优化应力分布",
                "expected_improvement": "减少应力集中点数量"
            })
            
        return recommendations