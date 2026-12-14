from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from .. import models, schemas
from datetime import datetime
import json
from .analysis import AnalysisService
from .motion_analyzer import MotionAnalyzer
from .environment_simulator import EnvironmentSimulator
from .parameter_validator import ParameterValidator
from .performance_calculator import PerformanceCalculator
import numpy as np
from .material_analyzer import MaterialAnalyzer
from .connection_validator import ConnectionValidator
from .property_calculator import PropertyCalculator
from .motor_analyzer import MotorAnalyzer
from .battery_analyzer import BatteryAnalyzer
from .transmission_analyzer import TransmissionAnalyzer

class SettingsService:
    def __init__(self):
        self.analysis_service = AnalysisService()
        self.motion_analyzer = MotionAnalyzer()
        self.environment_simulator = EnvironmentSimulator()
        self.parameter_validator = ParameterValidator()
        self.performance_calculator = PerformanceCalculator()

    def get_project_settings(self, db: Session, project_id: int, 
                           user_id: int) -> Optional[models.ProjectSettings]:
        return (db.query(models.ProjectSettings)
                .join(models.Project)
                .filter(models.Project.id == project_id,
                       models.Project.owner_id == user_id)
                .first())

    def update_project_settings(self, db: Session, project_id: int,
                              settings: schemas.ProjectSettings,
                              user_id: int) -> models.ProjectSettings:
        current_settings = self.get_project_settings(db, project_id, user_id)
        if not current_settings:
            raise ValueError("Settings not found")
        
        # 验证新设置
        validation_result = self._validate_settings(settings.dict())
        if not validation_result["is_valid"]:
            raise ValueError(f"Invalid settings: {validation_result['errors']}")
        
        # 更新设置
        for key, value in settings.dict(exclude_unset=True).items():
            setattr(current_settings, key, value)
        
        db.commit()
        db.refresh(current_settings)
        
        # 记录设置历史
        self._record_settings_history(db, project_id, current_settings)
        
        return current_settings

    def import_settings(self, db: Session, project_id: int, 
                       settings_file: Dict[str, Any], user_id: int) -> models.ProjectSettings:
        # 验证导入的设置
        validation_result = self._validate_settings(settings_file)
        if not validation_result["is_valid"]:
            raise ValueError(f"Invalid settings file: {validation_result['errors']}")
        
        current_settings = self.get_project_settings(db, project_id, user_id)
        if not current_settings:
            raise ValueError("Settings not found")
        
        # 更新设置
        for key, value in settings_file.items():
            if hasattr(current_settings, key):
                setattr(current_settings, key, value)
        
        db.commit()
        db.refresh(current_settings)
        
        return current_settings

    def export_settings(self, db: Session, project_id: int, 
                       user_id: int) -> Dict[str, Any]:
        settings = self.get_project_settings(db, project_id, user_id)
        if not settings:
            raise ValueError("Settings not found")
        
        return {
            "wing_parameters": {
                "wing_span": settings.wing_span,
                "wing_chord": settings.wing_chord,
                "wing_area": settings.wing_area,
                "twist_angle": settings.twist_angle,
                "dihedral_angle": settings.dihedral_angle,
                "attack_angle": settings.attack_angle
            },
            "material_parameters": {
                "membrane_material": settings.membrane_material,
                "frame_material": settings.frame_material,
                "joint_type": settings.joint_type
            },
            "power_parameters": {
                "motor_power": settings.motor_power,
                "motor_rpm": settings.motor_rpm,
                "drive_type": settings.drive_type,
                "battery_capacity": settings.battery_capacity,
                "voltage": settings.voltage,
                "energy_density": settings.energy_density
            },
            "control_parameters": {
                "control_frequency": settings.control_frequency,
                "response_time": settings.response_time,
                "control_mode": settings.control_mode
            }
        }

    def get_settings_history(self, db: Session, project_id: int, 
                           user_id: int) -> List[Dict[str, Any]]:
        settings_history = (db.query(models.SettingsHistory)
                          .join(models.Project)
                          .filter(models.Project.id == project_id,
                                 models.Project.owner_id == user_id)
                          .order_by(models.SettingsHistory.created_at.desc())
                          .all())
        
        return [
            {
                "id": history.id,
                "changes": history.changes,
                "created_at": history.created_at,
                "performance_impact": self._analyze_performance_impact(
                    json.loads(history.changes))
            }
            for history in settings_history
        ]

    def _validate_settings(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        # 验证几何参数
        if settings.get("wing_span", 0) <= 0:
            validation_results["errors"].append("Wing span must be positive")
        if settings.get("wing_chord", 0) <= 0:
            validation_results["errors"].append("Wing chord must be positive")
        
        # 验证角度参数
        if abs(settings.get("attack_angle", 0)) > 20:
            validation_results["warnings"].append("High attack angle may cause stall")
        
        # 验证材料参数
        if settings.get("membrane_material") not in ["nylon", "composite", "polymer"]:
            validation_results["errors"].append("Invalid membrane material")
        if settings.get("frame_material") not in ["carbon_fiber", "aluminum", "titanium"]:
            validation_results["errors"].append("Invalid frame material")
        
        validation_results["is_valid"] = len(validation_results["errors"]) == 0
        return validation_results

    def _record_settings_history(self, db: Session, project_id: int,
                               settings: models.ProjectSettings) -> None:
        settings_history = models.SettingsHistory(
            project_id=project_id,
            changes=json.dumps(settings.dict()),
            created_at=datetime.utcnow()
        )
        
        db.add(settings_history)
        db.commit()

    def _analyze_performance_impact(self, changes: Dict[str, Any]) -> Dict[str, float]:
        # 分析设置变更对性能的影响
        baseline_performance = self.analysis_service.calculate_wing_performance(changes)
        
        return {
            "lift_efficiency_change": baseline_performance["lift_to_drag_ratio"],
            "power_consumption_change": baseline_performance["power_consumption"],
            "stability_impact": baseline_performance["stability_metric"]
        }

class FlightParameterService:
    def __init__(self):
        self.motion_analyzer = MotionAnalyzer()
        self.environment_simulator = EnvironmentSimulator()
        self.parameter_validator = ParameterValidator()
        self.performance_calculator = PerformanceCalculator()
        
    def setup_flight_parameters(self, params: Dict[str, Any]) -> Dict[str, Any]:
        motion_params = {
            "flight_speed": params.get("flight_speed", 2.5),
            "flapping_frequency": params.get("flapping_frequency", 25),
            "flight_height": params.get("flight_height", 2)
        }
        
        environment_params = {
            "air_density": params.get("air_density", 1.225),
            "wind_speed": params.get("wind_speed", 2),
            "temperature": params.get("temperature", 20)
        }
        
        validated_params = self._validate_parameters(motion_params, environment_params)
        performance_metrics = self._calculate_performance_metrics(validated_params)
        stability_analysis = self._analyze_flight_stability(validated_params)
        
        return {
            "parameters": validated_params,
            "performance": performance_metrics,
            "stability": stability_analysis,
            "recommendations": self._generate_parameter_recommendations(validated_params)
        }

    def _validate_parameters(self, motion: Dict[str, float], 
                           environment: Dict[str, float]) -> Dict[str, Any]:
        motion_validation = self._validate_motion_parameters(motion)
        environment_validation = self._validate_environment_parameters(environment)
        
        if not motion_validation["is_valid"] or not environment_validation["is_valid"]:
            raise ValueError("Invalid flight parameters")
            
        reynolds_number = self._calculate_reynolds_number(motion["flight_speed"], 
                                                        environment["air_density"])
        strouhal_number = self._calculate_strouhal_number(motion["flapping_frequency"], 
                                                        motion["flight_speed"])
        
        return {
            "motion": motion,
            "environment": environment,
            "derived_parameters": {
                "reynolds_number": reynolds_number,
                "strouhal_number": strouhal_number,
                "reduced_frequency": self._calculate_reduced_frequency(motion, environment)
            }
        }

    def _validate_motion_parameters(self, params: Dict[str, float]) -> Dict[str, Any]:
        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        if params["flight_speed"] <= 0:
            validation_results["errors"].append("Flight speed must be positive")
            validation_results["is_valid"] = False
            
        if params["flapping_frequency"] <= 0:
            validation_results["errors"].append("Flapping frequency must be positive")
            validation_results["is_valid"] = False
            
        if params["flight_height"] < 0:
            validation_results["errors"].append("Flight height cannot be negative")
            validation_results["is_valid"] = False
            
        if params["flight_speed"] > 10:
            validation_results["warnings"].append("High flight speed may affect stability")
            
        if params["flapping_frequency"] > 50:
            validation_results["warnings"].append("High flapping frequency may cause structural issues")
            
        return validation_results

    def _validate_environment_parameters(self, params: Dict[str, float]) -> Dict[str, Any]:
        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        if params["air_density"] <= 0:
            validation_results["errors"].append("Air density must be positive")
            validation_results["is_valid"] = False
            
        if params["wind_speed"] < 0:
            validation_results["errors"].append("Wind speed cannot be negative")
            validation_results["is_valid"] = False
            
        if params["temperature"] < -50 or params["temperature"] > 50:
            validation_results["errors"].append("Temperature out of valid range")
            validation_results["is_valid"] = False
            
        if params["wind_speed"] > 5:
            validation_results["warnings"].append("High wind speed may affect flight stability")
            
        return validation_results

    def _calculate_performance_metrics(self, params: Dict[str, Any]) -> Dict[str, float]:
        motion = params["motion"]
        environment = params["environment"]
        
        power_required = self._calculate_power_requirement(motion, environment)
        lift_capacity = self._calculate_lift_capacity(motion, environment)
        endurance = self._calculate_flight_endurance(power_required)
        
        return {
            "power_required": power_required,
            "lift_capacity": lift_capacity,
            "endurance": endurance,
            "efficiency": self._calculate_flight_efficiency(power_required, lift_capacity),
            "stability_margin": self._calculate_stability_margin(params)
        }

    def _analyze_flight_stability(self, params: Dict[str, Any]) -> Dict[str, Any]:
        static_stability = self._analyze_static_stability(params)
        dynamic_stability = self._analyze_dynamic_stability(params)
        gust_response = self._analyze_gust_response(params)
        
        return {
            "static_stability": static_stability,
            "dynamic_stability": dynamic_stability,
            "gust_response": gust_response,
            "stability_envelope": self._calculate_stability_envelope(params),
            "critical_conditions": self._identify_critical_conditions(params)
        }

    def _generate_parameter_recommendations(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        performance_metrics = self._calculate_performance_metrics(params)
        stability_analysis = self._analyze_flight_stability(params)
        
        recommendations = []
        
        if performance_metrics["power_required"] > 100:
            recommendations.append({
                "parameter": "flapping_frequency",
                "current_value": params["motion"]["flapping_frequency"],
                "recommended_value": params["motion"]["flapping_frequency"] * 0.8,
                "reason": "Reduce power consumption",
                "impact": {
                    "power_reduction": "20%",
                    "lift_reduction": "10%"
                }
            })
            
        if stability_analysis["dynamic_stability"]["damping_ratio"] < 0.3:
            recommendations.append({
                "parameter": "flight_speed",
                "current_value": params["motion"]["flight_speed"],
                "recommended_value": params["motion"]["flight_speed"] * 1.2,
                "reason": "Improve dynamic stability",
                "impact": {
                    "stability_improvement": "25%",
                    "power_increase": "15%"
                }
            })
            
        return recommendations

    def _calculate_reynolds_number(self, velocity: float, density: float) -> float:
        characteristic_length = 0.1
        dynamic_viscosity = 1.81e-5
        
        return (density * velocity * characteristic_length) / dynamic_viscosity

    def _calculate_strouhal_number(self, frequency: float, velocity: float) -> float:
        characteristic_length = 0.1
        return (frequency * characteristic_length) / velocity

    def _calculate_reduced_frequency(self, motion: Dict[str, float], 
                                  environment: Dict[str, float]) -> float:
        chord = 0.05
        return (motion["flapping_frequency"] * np.pi * chord) / motion["flight_speed"]

    def _calculate_power_requirement(self, motion: Dict[str, float], 
                                  environment: Dict[str, float]) -> float:
        induced_power = self._calculate_induced_power(motion, environment)
        profile_power = self._calculate_profile_power(motion, environment)
        parasitic_power = self._calculate_parasitic_power(motion, environment)
        
        return induced_power + profile_power + parasitic_power

    def _calculate_lift_capacity(self, motion: Dict[str, float], 
                              environment: Dict[str, float]) -> float:
        wing_area = 0.02
        lift_coefficient = self._calculate_lift_coefficient(motion)
        dynamic_pressure = 0.5 * environment["air_density"] * motion["flight_speed"]**2
        
        return lift_coefficient * wing_area * dynamic_pressure

    def _calculate_flight_endurance(self, power_required: float) -> float:
        battery_capacity = 1000  # mAh
        voltage = 3.7  # V
        energy_available = battery_capacity * voltage * 3600 / 1000  # Joules
        
        return energy_available / power_required

    def _calculate_flight_efficiency(self, power: float, lift: float) -> float:
        return lift / power if power > 0 else 0

    def _calculate_stability_margin(self, params: Dict[str, Any]) -> float:
        static_margin = self._calculate_static_margin(params)
        dynamic_margin = self._calculate_dynamic_margin(params)
        
        return min(static_margin, dynamic_margin)

    def _analyze_static_stability(self, params: Dict[str, Any]) -> Dict[str, float]:
        return {
            "pitch_stability": self._calculate_pitch_stability(params),
            "roll_stability": self._calculate_roll_stability(params),
            "yaw_stability": self._calculate_yaw_stability(params),
            "static_margin": self._calculate_static_margin(params)
        }

    def _analyze_dynamic_stability(self, params: Dict[str, Any]) -> Dict[str, float]:
        return {
            "phugoid_mode": self._analyze_phugoid_mode(params),
            "short_period_mode": self._analyze_short_period_mode(params),
            "dutch_roll_mode": self._analyze_dutch_roll_mode(params),
            "spiral_mode": self._analyze_spiral_mode(params),
            "roll_subsidence": self._analyze_roll_subsidence(params)
        }

    def _analyze_gust_response(self, params: Dict[str, Any]) -> Dict[str, float]:
        return {
            "vertical_gust_sensitivity": self._calculate_vertical_gust_sensitivity(params),
            "lateral_gust_sensitivity": self._calculate_lateral_gust_sensitivity(params),
            "gust_load_factor": self._calculate_gust_load_factor(params),
            "recovery_time": self._calculate_gust_recovery_time(params)
        }

class MaterialParameterService:
    def __init__(self):
        self.material_analyzer = MaterialAnalyzer()
        self.connection_validator = ConnectionValidator()
        self.property_calculator = PropertyCalculator()
        
    def setup_material_parameters(self, params: Dict[str, Any]) -> Dict[str, Any]:
        membrane_params = {
            "elastic_modulus": params.get("membrane_elastic_modulus", 2.5),
            "poisson_ratio": params.get("membrane_poisson_ratio", 0.3),
            "density": params.get("membrane_density", 1.2),
            "material_type": params.get("membrane_material_type", "尼龙膜")
        }
        
        frame_params = {
            "elastic_modulus": params.get("frame_elastic_modulus", 120),
            "tensile_strength": params.get("frame_tensile_strength", 250),
            "density": params.get("frame_density", 2.8),
            "material_type": params.get("frame_material_type", "碳纤维杆")
        }
        
        connection_params = {
            "connection_type": params.get("connection_type", "柔性接头"),
            "connection_strength": params.get("connection_strength", 100)
        }
        
        validated_params = self._validate_material_parameters(
            membrane_params, frame_params, connection_params)
        
        material_properties = self._calculate_material_properties(validated_params)
        compatibility_analysis = self._analyze_material_compatibility(validated_params)
        
        return {
            "parameters": validated_params,
            "properties": material_properties,
            "compatibility": compatibility_analysis,
            "recommendations": self._generate_material_recommendations(validated_params)
        }

    def _validate_material_parameters(self, membrane: Dict[str, Any],
                                   frame: Dict[str, Any],
                                   connection: Dict[str, Any]) -> Dict[str, Any]:
        membrane_validation = self._validate_membrane_parameters(membrane)
        frame_validation = self._validate_frame_parameters(frame)
        connection_validation = self._validate_connection_parameters(connection)
        
        if not all(v["is_valid"] for v in [membrane_validation, frame_validation, 
                                         connection_validation]):
            raise ValueError("Invalid material parameters")
            
        composite_properties = self._calculate_composite_properties(membrane, frame)
        interface_properties = self._calculate_interface_properties(membrane, frame, connection)
        
        return {
            "membrane": membrane,
            "frame": frame,
            "connection": connection,
            "composite_properties": composite_properties,
            "interface_properties": interface_properties
        }

    def _validate_membrane_parameters(self, params: Dict[str, Any]) -> Dict[str, Any]:
        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        if params["elastic_modulus"] <= 0:
            validation_results["errors"].append("弹性模量必须为正值")
            validation_results["is_valid"] = False
            
        if not 0 < params["poisson_ratio"] < 0.5:
            validation_results["errors"].append("泊松比必须在0到0.5之间")
            validation_results["is_valid"] = False
            
        if params["density"] <= 0:
            validation_results["errors"].append("密度必须为正值")
            validation_results["is_valid"] = False
            
        if params["elastic_modulus"] > 5:
            validation_results["warnings"].append("膜材弹性模量偏高可能影响柔性")
            
        return validation_results

    def _validate_frame_parameters(self, params: Dict[str, Any]) -> Dict[str, Any]:
        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        if params["elastic_modulus"] <= 0:
            validation_results["errors"].append("弹性模量必须为正值")
            validation_results["is_valid"] = False
            
        if params["tensile_strength"] <= 0:
            validation_results["errors"].append("抗张强度必须为正值")
            validation_results["is_valid"] = False
            
        if params["density"] <= 0:
            validation_results["errors"].append("密度必须为正值")
            validation_results["is_valid"] = False
            
        if params["tensile_strength"] < 200:
            validation_results["warnings"].append("框架材料强度可能不足")
            
        return validation_results

    def _calculate_material_properties(self, params: Dict[str, Any]) -> Dict[str, Any]:
        membrane = params["membrane"]
        frame = params["frame"]
        
        stiffness_matrix = self._calculate_stiffness_matrix(membrane, frame)
        strength_properties = self._calculate_strength_properties(membrane, frame)
        thermal_properties = self._calculate_thermal_properties(membrane, frame)
        
        return {
            "stiffness": stiffness_matrix,
            "strength": strength_properties,
            "thermal": thermal_properties,
            "weight": self._calculate_total_weight(params),
            "cost": self._estimate_material_cost(params)
        }

    def _analyze_material_compatibility(self, params: Dict[str, Any]) -> Dict[str, Any]:
        thermal_compatibility = self._analyze_thermal_compatibility(params)
        chemical_compatibility = self._analyze_chemical_compatibility(params)
        mechanical_compatibility = self._analyze_mechanical_compatibility(params)
        
        return {
            "thermal_compatibility": thermal_compatibility,
            "chemical_compatibility": chemical_compatibility,
            "mechanical_compatibility": mechanical_compatibility,
            "interface_strength": self._calculate_interface_strength(params),
            "failure_modes": self._identify_potential_failure_modes(params)
        }

    def _calculate_composite_properties(self, membrane: Dict[str, Any], 
                                     frame: Dict[str, Any]) -> Dict[str, Any]:
        volume_fraction = self._calculate_volume_fraction(membrane, frame)
        effective_modulus = self._calculate_effective_modulus(membrane, frame, volume_fraction)
        effective_strength = self._calculate_effective_strength(membrane, frame, volume_fraction)
        
        return {
            "effective_modulus": effective_modulus,
            "effective_strength": effective_strength,
            "volume_fraction": volume_fraction,
            "density": self._calculate_effective_density(membrane, frame, volume_fraction)
        }

    def _calculate_interface_properties(self, membrane: Dict[str, Any],
                                     frame: Dict[str, Any],
                                     connection: Dict[str, Any]) -> Dict[str, Any]:
        shear_strength = self._calculate_interface_shear_strength(membrane, frame, connection)
        peel_strength = self._calculate_interface_peel_strength(membrane, frame, connection)
        fatigue_life = self._estimate_interface_fatigue_life(membrane, frame, connection)
        
        return {
            "shear_strength": shear_strength,
            "peel_strength": peel_strength,
            "fatigue_life": fatigue_life,
            "stress_concentration": self._calculate_stress_concentration(connection)
        }

    def _generate_material_recommendations(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        material_properties = self._calculate_material_properties(params)
        compatibility_analysis = self._analyze_material_compatibility(params)
        
        recommendations = []
        
        if material_properties["weight"] > 50:
            recommendations.append({
                "parameter": "frame_material",
                "current_value": params["frame"]["material_type"],
                "recommended_value": "高模量碳纤维",
                "reason": "减轻结构重量",
                "impact": {
                    "weight_reduction": "30%",
                    "cost_increase": "25%"
                }
            })
            
        if compatibility_analysis["interface_strength"] < 80:
            recommendations.append({
                "parameter": "connection_type",
                "current_value": params["connection"]["connection_type"],
                "recommended_value": "复合材料接头",
                "reason": "提高接头强度",
                "impact": {
                    "strength_improvement": "40%",
                    "weight_increase": "10%"
                }
            })
            
        return recommendations

    def _calculate_stiffness_matrix(self, membrane: Dict[str, Any], 
                                  frame: Dict[str, Any]) -> np.ndarray:
        E_m = membrane["elastic_modulus"]
        nu_m = membrane["poisson_ratio"]
        E_f = frame["elastic_modulus"]
        
        D = np.zeros((6, 6))
        D[0:3, 0:3] = E_m / (1 - nu_m**2) * np.array([
            [1, nu_m, 0],
            [nu_m, 1, 0],
            [0, 0, (1-nu_m)/2]
        ])
        
        return D

    def _calculate_strength_properties(self, membrane: Dict[str, Any], 
                                    frame: Dict[str, Any]) -> Dict[str, float]:
        return {
            "tensile_strength": frame["tensile_strength"],
            "compressive_strength": frame["tensile_strength"] * 0.8,
            "shear_strength": frame["tensile_strength"] * 0.6,
            "fatigue_limit": frame["tensile_strength"] * 0.4
        }

    def _calculate_thermal_properties(self, membrane: Dict[str, Any], 
                                   frame: Dict[str, Any]) -> Dict[str, float]:
        return {
            "thermal_expansion": 2.3e-6,
            "thermal_conductivity": 5.0,
            "specific_heat": 1200.0,
            "max_service_temperature": 150.0
        }

    def _analyze_thermal_compatibility(self, params: Dict[str, Any]) -> Dict[str, float]:
        membrane = params["membrane"]
        frame = params["frame"]
        
        cte_difference = abs(self._get_thermal_expansion_coefficient(membrane) - 
                           self._get_thermal_expansion_coefficient(frame))
        
        thermal_stress = self._calculate_thermal_stress(cte_difference, params)
        
        return {
            "cte_mismatch": cte_difference,
            "thermal_stress": thermal_stress,
            "thermal_fatigue_life": self._estimate_thermal_fatigue_life(thermal_stress),
            "temperature_limit": min(self._get_max_service_temperature(membrane),
                                  self._get_max_service_temperature(frame))
        }

    def _analyze_chemical_compatibility(self, params: Dict[str, Any]) -> Dict[str, Any]:
        membrane = params["membrane"]
        frame = params["frame"]
        
        return {
            "galvanic_corrosion_risk": self._assess_galvanic_corrosion_risk(membrane, frame),
            "environmental_resistance": self._assess_environmental_resistance(params),
            "chemical_degradation_rate": self._estimate_degradation_rate(params),
            "service_life_estimate": self._estimate_chemical_service_life(params)
        }

    def _analyze_mechanical_compatibility(self, params: Dict[str, Any]) -> Dict[str, Any]:
        membrane = params["membrane"]
        frame = params["frame"]
        connection = params["connection"]
        
        stiffness_ratio = frame["elastic_modulus"] / membrane["elastic_modulus"]
        strength_ratio = frame["tensile_strength"] / connection["connection_strength"]
        
        return {
            "stiffness_compatibility": self._assess_stiffness_compatibility(stiffness_ratio),
            "strength_compatibility": self._assess_strength_compatibility(strength_ratio),
            "fatigue_compatibility": self._assess_fatigue_compatibility(params),
            "failure_risk": self._assess_failure_risk(params)
        }

class PowerSystemService:
    def __init__(self):
        self.motor_analyzer = MotorAnalyzer()
        self.battery_analyzer = BatteryAnalyzer()
        self.transmission_analyzer = TransmissionAnalyzer()
        
    def setup_power_system(self, params: Dict[str, Any]) -> Dict[str, Any]:
        motor_params = {
            "power": params.get("motor_power", 5.0),
            "speed": params.get("motor_speed", 3000),
            "drive_type": params.get("drive_type", "直接驱动")
        }
        
        battery_params = {
            "capacity": params.get("battery_capacity", 500),
            "voltage": params.get("operating_voltage", 7.4),
            "energy_density": params.get("energy_density", 200)
        }
        
        transmission_params = {
            "ratio": params.get("transmission_ratio", 2.5),
            "efficiency": params.get("mechanical_efficiency", 85),
            "type": params.get("transmission_type", "齿轮传动")
        }
        
        validated_params = self._validate_power_parameters(
            motor_params, battery_params, transmission_params)
        
        performance_analysis = self._analyze_system_performance(validated_params)
        efficiency_analysis = self._analyze_system_efficiency(validated_params)
        
        return {
            "parameters": validated_params,
            "performance": performance_analysis,
            "efficiency": efficiency_analysis,
            "recommendations": self._generate_power_recommendations(validated_params)
        }

    def _validate_power_parameters(self, motor: Dict[str, Any],
                                battery: Dict[str, Any],
                                transmission: Dict[str, Any]) -> Dict[str, Any]:
        motor_validation = self._validate_motor_parameters(motor)
        battery_validation = self._validate_battery_parameters(battery)
        transmission_validation = self._validate_transmission_parameters(transmission)
        
        if not all(v["is_valid"] for v in [motor_validation, battery_validation,
                                         transmission_validation]):
            raise ValueError("Invalid power system parameters")
            
        system_compatibility = self._check_system_compatibility(motor, battery, transmission)
        power_requirements = self._calculate_power_requirements(motor, transmission)
        
        return {
            "motor": motor,
            "battery": battery,
            "transmission": transmission,
            "compatibility": system_compatibility,
            "power_requirements": power_requirements
        }

    def _validate_motor_parameters(self, params: Dict[str, Any]) -> Dict[str, Any]:
        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        if params["power"] <= 0:
            validation_results["errors"].append("电机功率必须为正值")
            validation_results["is_valid"] = False
            
        if params["speed"] <= 0:
            validation_results["errors"].append("电机转速必须为正值")
            validation_results["is_valid"] = False
            
        if params["power"] > 10:
            validation_results["warnings"].append("电机功率可能过大")
            
        if params["speed"] > 5000:
            validation_results["warnings"].append("电机转速可能过高")
            
        return validation_results

    def _validate_battery_parameters(self, params: Dict[str, Any]) -> Dict[str, Any]:
        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        if params["capacity"] <= 0:
            validation_results["errors"].append("电池容量必须为正值")
            validation_results["is_valid"] = False
            
        if params["voltage"] <= 0:
            validation_results["errors"].append("工作电压必须为正值")
            validation_results["is_valid"] = False
            
        if params["energy_density"] <= 0:
            validation_results["errors"].append("能量密度必须为正值")
            validation_results["is_valid"] = False
            
        if params["capacity"] < 300:
            validation_results["warnings"].append("电池容量可能不足")
            
        return validation_results

    def _validate_transmission_parameters(self, params: Dict[str, Any]) -> Dict[str, Any]:
        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        if params["ratio"] <= 0:
            validation_results["errors"].append("传动比必须为正值")
            validation_results["is_valid"] = False
            
        if params["efficiency"] <= 0 or params["efficiency"] > 100:
            validation_results["errors"].append("机械效率必须在0-100之间")
            validation_results["is_valid"] = False
            
        if params["ratio"] > 5:
            validation_results["warnings"].append("传动比可能过大")
            
        if params["efficiency"] < 70:
            validation_results["warnings"].append("机械效率偏低")
            
        return validation_results

    def _check_system_compatibility(self, motor: Dict[str, Any],
                                 battery: Dict[str, Any],
                                 transmission: Dict[str, Any]) -> Dict[str, Any]:
        power_match = self._check_power_matching(motor, battery)
        mechanical_match = self._check_mechanical_matching(motor, transmission)
        thermal_analysis = self._analyze_thermal_characteristics(motor, battery)
        
        return {
            "power_matching": power_match,
            "mechanical_matching": mechanical_match,
            "thermal_characteristics": thermal_analysis,
            "system_constraints": self._identify_system_constraints(motor, battery, transmission)
        }

    def _analyze_system_performance(self, params: Dict[str, Any]) -> Dict[str, Any]:
        motor = params["motor"]
        battery = params["battery"]
        transmission = params["transmission"]
        
        output_power = motor["power"] * transmission["efficiency"] / 100
        operation_time = self._calculate_operation_time(battery, output_power)
        thermal_load = self._calculate_thermal_load(motor, transmission)
        
        return {
            "output_power": output_power,
            "operation_time": operation_time,
            "thermal_load": thermal_load,
            "power_density": output_power / (motor["power"] + battery["capacity"] * battery["voltage"]),
            "system_reliability": self._estimate_system_reliability(params)
        }

    def _analyze_system_efficiency(self, params: Dict[str, Any]) -> Dict[str, Any]:
        motor_efficiency = self._calculate_motor_efficiency(params["motor"])
        battery_efficiency = self._calculate_battery_efficiency(params["battery"])
        transmission_efficiency = params["transmission"]["efficiency"] / 100
        
        total_efficiency = motor_efficiency * battery_efficiency * transmission_efficiency
        
        return {
            "motor_efficiency": motor_efficiency,
            "battery_efficiency": battery_efficiency,
            "transmission_efficiency": transmission_efficiency,
            "total_efficiency": total_efficiency,
            "energy_loss_distribution": self._analyze_energy_losses(params)
        }

    def _generate_power_recommendations(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        performance = self._analyze_system_performance(params)
        efficiency = self._analyze_system_efficiency(params)
        
        recommendations = []
        
        if performance["output_power"] < params["power_requirements"]["minimum_power"]:
            recommendations.append({
                "parameter": "motor_power",
                "current_value": params["motor"]["power"],
                "recommended_value": params["motor"]["power"] * 1.2,
                "reason": "提高输出功率",
                "impact": {
                    "power_increase": "20%",
                    "efficiency_decrease": "5%"
                }
            })
            
        if efficiency["total_efficiency"] < 0.6:
            recommendations.append({
                "parameter": "transmission_type",
                "current_value": params["transmission"]["type"],
                "recommended_value": "高效齿轮传动",
                "reason": "提高系统效率",
                "impact": {
                    "efficiency_increase": "15%",
                    "cost_increase": "30%"
                }
            })
            
        return recommendations

    def _calculate_operation_time(self, battery: Dict[str, Any], 
                               output_power: float) -> float:
        energy_available = battery["capacity"] * battery["voltage"] / 1000  # Wh
        return energy_available / output_power * 60  # minutes

    def _calculate_thermal_load(self, motor: Dict[str, Any],
                             transmission: Dict[str, Any]) -> float:
        power_loss = motor["power"] * (1 - transmission["efficiency"] / 100)
        return power_loss * 0.8  # 80% converts to heat

    def _estimate_system_reliability(self, params: Dict[str, Any]) -> float:
        motor_reliability = self._estimate_motor_reliability(params["motor"])
        battery_reliability = self._estimate_battery_reliability(params["battery"])
        transmission_reliability = self._estimate_transmission_reliability(params["transmission"])
        
        return motor_reliability * battery_reliability * transmission_reliability

    def _analyze_energy_losses(self, params: Dict[str, Any]) -> Dict[str, float]:
        motor = params["motor"]
        transmission = params["transmission"]
        
        motor_losses = motor["power"] * (1 - self._calculate_motor_efficiency(motor))
        transmission_losses = motor["power"] * (1 - transmission["efficiency"] / 100)
        
        return {
            "motor_losses": motor_losses,
            "transmission_losses": transmission_losses,
            "total_losses": motor_losses + transmission_losses
        } 