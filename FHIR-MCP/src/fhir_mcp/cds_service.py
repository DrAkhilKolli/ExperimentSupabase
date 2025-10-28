"""
Clinical Decision Support (CDS) Integration for FHIR-MCP.

This module implements CDS Hooks specification and clinical rules engine with:
- CDS Hooks discovery and execution
- Card rendering and user actions
- Clinical rules evaluation
- Integration with external CDS services
- Risk assessment and recommendations
"""

from typing import Dict, Any, List, Optional, Callable, Tuple
from datetime import datetime, timezone, date
from enum import Enum
import math
import hashlib
import json
from pydantic import BaseModel, Field
from loguru import logger

from .fhir_client import FHIRClient, get_default_fhir_client
from .error_handling import FHIROperationError


class CDSHookType(str, Enum):
    """Standard CDS Hook types."""
    PATIENT_VIEW = "patient-view"
    MEDICATION_PRESCRIBE = "medication-prescribe"
    ORDER_SELECT = "order-select"
    ORDER_SIGN = "order-sign"
    ENCOUNTER_START = "encounter-start"
    ENCOUNTER_DISCHARGE = "encounter-discharge"
    APPOINTMENT_BOOK = "appointment-book"


class IndicatorType(str, Enum):
    """CDS Card indicator severity."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    ERROR = "error"


class ActionType(str, Enum):
    """CDS Card action types."""
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"


# === CDS Hooks Models ===

class CDSHookPrefetch(BaseModel):
    """Prefetch template for CDS Hook."""
    key: str
    query: str


class CDSHook(BaseModel):
    """CDS Hook definition."""
    hook: str
    title: str
    description: str
    id: str
    prefetch: Optional[Dict[str, str]] = None


class CDSContext(BaseModel):
    """Context data for CDS Hook invocation."""
    userId: str
    patientId: Optional[str] = None
    encounterId: Optional[str] = None
    draftOrders: Optional[Dict[str, Any]] = None
    medications: Optional[List[Dict[str, Any]]] = None
    selections: Optional[List[str]] = None


class CDSSource(BaseModel):
    """Source of CDS advice."""
    label: str
    url: Optional[str] = None
    icon: Optional[str] = None
    topic: Optional[Dict[str, Any]] = None


class CDSLink(BaseModel):
    """Hyperlink in a CDS Card."""
    label: str
    url: str
    type: str = "absolute"
    appContext: Optional[str] = None


class CDSAction(BaseModel):
    """Suggested action in a CDS Card."""
    type: ActionType
    description: str
    resource: Optional[Dict[str, Any]] = None
    resourceId: Optional[List[str]] = None


class CDSSuggestion(BaseModel):
    """Suggestion within a CDS Card."""
    label: str
    uuid: Optional[str] = None
    actions: Optional[List[CDSAction]] = None
    isRecommended: Optional[bool] = None


class CDSCard(BaseModel):
    """CDS Hooks Card response."""
    uuid: str
    summary: str
    detail: Optional[str] = None
    indicator: IndicatorType
    source: CDSSource
    suggestions: Optional[List[CDSSuggestion]] = None
    links: Optional[List[CDSLink]] = None
    selectionBehavior: Optional[str] = "at-most-one"
    overrideReasons: Optional[List[Dict[str, str]]] = None


class CDSRequest(BaseModel):
    """CDS Hook request."""
    hook: str
    hookInstance: str
    context: CDSContext
    fhirServer: Optional[str] = None
    fhirAuthorization: Optional[Dict[str, str]] = None
    prefetch: Optional[Dict[str, Any]] = None


class CDSResponse(BaseModel):
    """CDS Hook response."""
    cards: List[CDSCard]


# === Clinical Rules ===

class RuleCondition(BaseModel):
    """Condition for clinical rule."""
    type: str  # observation, condition, medication, etc.
    code: Optional[str] = None
    system: Optional[str] = None
    operator: str = "equals"  # equals, greater, less, contains, exists
    value: Optional[Any] = None


class MLModelType(str, Enum):
    """Supported machine learning model types for clinical rules."""
    LOGISTIC_REGRESSION = "logistic_regression"


class MLFeatureSource(str, Enum):
    """Sources for ML feature extraction."""
    AGE = "age_years"
    CHRONIC_CONDITION_COUNT = "chronic_condition_count"
    ABNORMAL_OBSERVATION_COUNT = "abnormal_observation_count"
    HYPERTENSION_DIAGNOSIS = "hypertension_diagnosis"
    RECENT_SYSTOLIC_BP = "recent_systolic_bp"
    RECENT_DIASTOLIC_BP = "recent_diastolic_bp"
    BMI = "body_mass_index"


class MLFeature(BaseModel):
    """Configuration for a single feature used by an ML-backed rule."""
    name: str
    source: MLFeatureSource
    weight: float
    default: float = 0.0
    scale: float = 1.0


class MachineLearningModelConfig(BaseModel):
    """Definition for an ML model used to evaluate a clinical rule."""
    model_type: MLModelType = MLModelType.LOGISTIC_REGRESSION
    bias: float = 0.0
    threshold: float = 0.5
    features: List[MLFeature]


class ClinicalRule(BaseModel):
    """Clinical decision rule."""
    id: str
    name: str
    description: str
    hook: CDSHookType
    conditions: List[RuleCondition] = Field(default_factory=list)
    card_template: Dict[str, Any]
    priority: int = 5  # 1-10, higher = more important
    enabled: bool = True
    ml_model: Optional[MachineLearningModelConfig] = None


# === CDS Service ===

class CDSService:
    """
    Clinical Decision Support Service.
    
    Implements CDS Hooks specification and clinical rules engine.
    """
    
    def __init__(self, fhir_client: Optional[FHIRClient] = None):
        """Initialize CDS service."""
        self.fhir_client = fhir_client
        self._hooks: Dict[str, CDSHook] = {}
        self._rules: Dict[str, ClinicalRule] = {}
        self._custom_handlers: Dict[str, Callable] = {}
        
        # Register default hooks
        self._register_default_hooks()
        self._register_default_rules()
    
    def _register_default_hooks(self):
        """Register standard CDS Hooks."""
        self.register_hook(CDSHook(
            hook=CDSHookType.PATIENT_VIEW,
            title="Patient View",
            description="Invoked when a patient chart is opened",
            id="patient-view",
            prefetch={
                "patient": "Patient/{{context.patientId}}",
                "conditions": "Condition?patient={{context.patientId}}",
                "medications": "MedicationRequest?patient={{context.patientId}}&status=active",
                "observations": "Observation?patient={{context.patientId}}&_sort=-date&_count=10"
            }
        ))
        
        self.register_hook(CDSHook(
            hook=CDSHookType.MEDICATION_PRESCRIBE,
            title="Medication Prescribe",
            description="Invoked when prescribing medications",
            id="medication-prescribe",
            prefetch={
                "patient": "Patient/{{context.patientId}}",
                "medications": "MedicationRequest?patient={{context.patientId}}&status=active",
                "allergies": "AllergyIntolerance?patient={{context.patientId}}&clinical-status=active"
            }
        ))
        
        self.register_hook(CDSHook(
            hook=CDSHookType.ORDER_SELECT,
            title="Order Select",
            description="Invoked when orders are selected",
            id="order-select",
            prefetch={
                "patient": "Patient/{{context.patientId}}",
                "conditions": "Condition?patient={{context.patientId}}&clinical-status=active"
            }
        ))
    
    def _register_default_rules(self):
        """Register default clinical rules."""
        # Rule: High blood pressure alert
        self.register_rule(ClinicalRule(
            id="high-bp-alert",
            name="High Blood Pressure Alert",
            description="Alert when blood pressure is elevated",
            hook=CDSHookType.PATIENT_VIEW,
            conditions=[
                RuleCondition(
                    type="observation",
                    code="85354-9",  # Blood pressure
                    system="http://loinc.org",
                    operator="greater",
                    value={"systolic": 140, "diastolic": 90}
                )
            ],
            card_template={
                "summary": "Elevated Blood Pressure Detected",
                "detail": "Patient has blood pressure readings above 140/90 mmHg. Consider hypertension evaluation.",
                "indicator": IndicatorType.WARNING,
                "source": {
                    "label": "Clinical Guidelines",
                    "url": "https://www.heart.org/en/health-topics/high-blood-pressure"
                }
            },
            priority=7
        ))
        
        # Rule: Drug-allergy interaction
        self.register_rule(ClinicalRule(
            id="drug-allergy-check",
            name="Drug-Allergy Interaction",
            description="Check for drug allergies when prescribing",
            hook=CDSHookType.MEDICATION_PRESCRIBE,
            conditions=[
                RuleCondition(
                    type="allergy",
                    operator="contains",
                    value="medication"
                )
            ],
            card_template={
                "summary": "Potential Drug Allergy Detected",
                "detail": "Patient has documented allergy to {allergen}. Verify medication safety.",
                "indicator": IndicatorType.CRITICAL,
                "source": {
                    "label": "Allergy Database"
                }
            },
            priority=10
        ))
        
        # Rule: Duplicate therapy check
        self.register_rule(ClinicalRule(
            id="duplicate-therapy",
            name="Duplicate Therapy Check",
            description="Alert for duplicate drug classes",
            hook=CDSHookType.MEDICATION_PRESCRIBE,
            conditions=[
                RuleCondition(
                    type="medication",
                    operator="exists",
                    value="same_class"
                )
            ],
            card_template={
                "summary": "Duplicate Therapy Detected",
                "detail": "Patient is already taking a medication in the same therapeutic class.",
                "indicator": IndicatorType.WARNING,
                "source": {
                    "label": "Drug Database"
                }
            },
            priority=8
        ))

        # Rule: Machine learning-based fall risk prediction
        self.register_rule(ClinicalRule(
            id="ml-fall-risk",
            name="Predictive Fall Risk",
            description="Machine learning model highlighting elevated fall risk",
            hook=CDSHookType.PATIENT_VIEW,
            card_template={
                "summary": "Elevated Fall Risk ({probability_percent})",
                "detail": (
                    "The predictive model estimates a {probability_percent} probability of a preventable fall in the next 90 days. "
                    "Primary drivers: {ml_top_features}."
                ),
                "indicator": IndicatorType.WARNING,
                "source": {
                    "label": "MCP Predictive Analytics",
                    "url": "https://github.com/DrAkhilKolli/FHIR-MCP"
                },
                "links": [
                    {
                        "label": "Review fall prevention plan",
                        "url": "https://www.cdc.gov/falls/index.html"
                    }
                ]
            },
            priority=9,
            ml_model=MachineLearningModelConfig(
                bias=-5.2,
                threshold=0.65,
                features=[
                    MLFeature(name="age_years", source=MLFeatureSource.AGE, weight=0.045, default=0.0),
                    MLFeature(name="chronic_conditions", source=MLFeatureSource.CHRONIC_CONDITION_COUNT, weight=0.75, default=0.0),
                    MLFeature(name="abnormal_observations", source=MLFeatureSource.ABNORMAL_OBSERVATION_COUNT, weight=0.4, default=0.0),
                    MLFeature(name="hypertension_flag", source=MLFeatureSource.HYPERTENSION_DIAGNOSIS, weight=1.1, default=0.0),
                    MLFeature(name="body_mass_index", source=MLFeatureSource.BMI, weight=0.06, default=0.0)
                ]
            )
        ))
    
    def register_hook(self, hook: CDSHook):
        """Register a CDS Hook."""
        self._hooks[hook.id] = hook
        logger.info(f"Registered CDS Hook: {hook.id} ({hook.hook})")
    
    def register_rule(self, rule: ClinicalRule):
        """Register a clinical rule."""
        self._rules[rule.id] = rule
        logger.info(f"Registered clinical rule: {rule.id}")
    
    def register_custom_handler(self, hook_id: str, handler: Callable):
        """Register custom handler for a hook."""
        self._custom_handlers[hook_id] = handler
        logger.info(f"Registered custom handler for hook: {hook_id}")
    
    def get_hooks(self) -> List[CDSHook]:
        """Get all registered hooks."""
        return list(self._hooks.values())
    
    def get_hook(self, hook_id: str) -> Optional[CDSHook]:
        """Get a specific hook by ID."""
        return self._hooks.get(hook_id)
    
    def get_rules(self) -> List[ClinicalRule]:
        """Get all registered clinical rules."""
        return list(self._rules.values())
    
    def get_rule(self, rule_id: str) -> Optional[ClinicalRule]:
        """Get a specific rule by ID."""
        return self._rules.get(rule_id)
    
    async def invoke_hook(
        self,
        hook_id: str,
        request: CDSRequest
    ) -> CDSResponse:
        """
        Invoke a CDS Hook.
        
        Args:
            hook_id: ID of the hook to invoke
            request: CDS Hook request data
            
        Returns:
            CDS Hook response with cards
        """
        hook = self._hooks.get(hook_id)
        if not hook:
            raise ValueError(f"Unknown hook: {hook_id}")
        
        logger.info(f"Invoking CDS Hook: {hook_id} for patient {request.context.patientId}")
        
        # Collect cards from all sources
        cards = []
        
        # Check custom handlers
        if hook_id in self._custom_handlers:
            custom_cards = await self._custom_handlers[hook_id](request)
            cards.extend(custom_cards)
        
        # Evaluate clinical rules
        rule_cards = await self._evaluate_rules(hook.hook, request)
        cards.extend(rule_cards)
        
        # Sort by priority (indicator severity)
        cards.sort(key=lambda c: self._card_priority(c), reverse=True)
        
        logger.info(f"CDS Hook {hook_id} returned {len(cards)} cards")
        return CDSResponse(cards=cards)
    
    def _card_priority(self, card: CDSCard) -> int:
        """Get numeric priority for card sorting."""
        priority_map = {
            IndicatorType.CRITICAL: 10,
            IndicatorType.ERROR: 8,
            IndicatorType.WARNING: 5,
            IndicatorType.INFO: 2
        }
        return priority_map.get(card.indicator, 0)
    
    async def _evaluate_rules(
        self,
        hook_type: str,
        request: CDSRequest
    ) -> List[CDSCard]:
        """Evaluate clinical rules for a hook invocation."""
        cards = []
        
        # Get rules for this hook type
        applicable_rules = [
            rule for rule in self._rules.values()
            if rule.hook == hook_type and rule.enabled
        ]
        
        # Sort by priority
        applicable_rules.sort(key=lambda r: r.priority, reverse=True)
        
        for rule in applicable_rules:
            try:
                context_data: Dict[str, Any] = {}

                # Evaluate rule conditions if any are defined
                conditions_met = True
                if rule.conditions:
                    conditions_met = await self._evaluate_conditions(rule.conditions, request)

                if not conditions_met:
                    continue

                # Evaluate optional machine learning model
                if rule.ml_model:
                    ml_result = await self._evaluate_ml_model(rule.ml_model, request)
                    if not ml_result.get("triggered"):
                        continue
                    context_data.update(ml_result.get("context", {}))

                # Create card from template
                card = await self._create_card_from_rule(rule, request, context_data)
                if card:
                    cards.append(card)
            except Exception as e:
                logger.error(f"Error evaluating rule {rule.id}: {e}")
        
        return cards
    
    async def _evaluate_conditions(
        self,
        conditions: List[RuleCondition],
        request: CDSRequest
    ) -> bool:
        """Evaluate if all rule conditions are met."""
        for condition in conditions:
            if not await self._evaluate_condition(condition, request):
                return False
        return True
    
    async def _evaluate_condition(
        self,
        condition: RuleCondition,
        request: CDSRequest
    ) -> bool:
        """Evaluate a single condition."""
        try:
            # Get relevant data from prefetch or FHIR server
            if condition.type == "observation":
                return await self._check_observation_condition(condition, request)
            elif condition.type == "condition":
                return await self._check_condition_condition(condition, request)
            elif condition.type == "medication":
                return await self._check_medication_condition(condition, request)
            elif condition.type == "allergy":
                return await self._check_allergy_condition(condition, request)
            else:
                logger.warning(f"Unknown condition type: {condition.type}")
                return False
        except Exception as e:
            logger.error(f"Error evaluating condition: {e}")
            return False
    
    async def _check_observation_condition(
        self,
        condition: RuleCondition,
        request: CDSRequest
    ) -> bool:
        """Check observation-based condition."""
        # Get observations from prefetch or fetch from FHIR
        observations = []
        if request.prefetch and "observations" in request.prefetch:
            bundle = request.prefetch["observations"]
            if bundle.get("entry"):
                observations = [e["resource"] for e in bundle["entry"]]
        
        # Find matching observations
        for obs in observations:
            code_match = False
            if condition.code and obs.get("code", {}).get("coding"):
                for coding in obs["code"]["coding"]:
                    if coding.get("code") == condition.code:
                        code_match = True
                        break
            
            if code_match:
                # Check value against condition
                if condition.operator == "greater":
                    # For blood pressure, check component values
                    if obs.get("component"):
                        for component in obs["component"]:
                            code = component.get("code", {}).get("coding", [{}])[0].get("code")
                            value = component.get("valueQuantity", {}).get("value")
                            if code == "8480-6" and value and value > condition.value.get("systolic", 140):
                                return True
                            if code == "8462-4" and value and value > condition.value.get("diastolic", 90):
                                return True
                
                return True
        
        return False
    
    async def _check_condition_condition(
        self,
        condition: RuleCondition,
        request: CDSRequest
    ) -> bool:
        """Check condition (diagnosis) based rule."""
        conditions = []
        if request.prefetch and "conditions" in request.prefetch:
            bundle = request.prefetch["conditions"]
            if bundle.get("entry"):
                conditions = [e["resource"] for e in bundle["entry"]]
        
        for cond in conditions:
            if condition.code:
                code_match = False
                if cond.get("code", {}).get("coding"):
                    for coding in cond["code"]["coding"]:
                        if coding.get("code") == condition.code:
                            code_match = True
                            break
                if code_match:
                    return True
        
        return False
    
    async def _check_medication_condition(
        self,
        condition: RuleCondition,
        request: CDSRequest
    ) -> bool:
        """Check medication-based condition."""
        medications = []
        
        # Check draft orders
        if request.context.draftOrders:
            medications.extend(request.context.draftOrders.get("entry", []))
        
        # Check active medications from prefetch
        if request.prefetch and "medications" in request.prefetch:
            bundle = request.prefetch["medications"]
            if bundle.get("entry"):
                medications.extend([e["resource"] for e in bundle["entry"]])
        
        if condition.operator == "exists":
            return len(medications) > 0
        
        return False
    
    async def _check_allergy_condition(
        self,
        condition: RuleCondition,
        request: CDSRequest
    ) -> bool:
        """Check allergy-based condition."""
        allergies = []
        if request.prefetch and "allergies" in request.prefetch:
            bundle = request.prefetch["allergies"]
            if bundle.get("entry"):
                allergies = [e["resource"] for e in bundle["entry"]]
        
        if condition.operator == "contains":
            return len(allergies) > 0
        
        return False
    
    async def _evaluate_ml_model(
        self,
        model_config: MachineLearningModelConfig,
        request: CDSRequest
    ) -> Dict[str, Any]:
        """Evaluate a machine learning model backing a clinical rule."""
        patient = await self._get_patient_resource(request)
        if not patient:
            logger.debug("ML evaluation skipped: patient resource unavailable")
            return {"triggered": False}

        conditions = await self._get_condition_resources(request)
        observations = await self._get_observation_resources(request)

        feature_values: Dict[str, float] = {}
        contributions: Dict[str, float] = {}
        linear_score = model_config.bias

        for feature in model_config.features:
            raw_value = self._compute_feature_value(feature, patient, conditions, observations)
            scaled_value = raw_value * feature.scale
            feature_values[feature.name] = scaled_value
            contribution = feature.weight * scaled_value
            contributions[feature.name] = contribution
            linear_score += contribution

        probability = self._logistic(linear_score)
        triggered = probability >= model_config.threshold

        top_features = sorted(contributions.items(), key=lambda kv: abs(kv[1]), reverse=True)
        top_feature_summary = ", ".join(
            f"{name} ({value:+.2f})" for name, value in top_features[:3]
        ) if top_features else "N/A"

        context: Dict[str, Any] = {
            "probability_percent": f"{probability * 100:.1f}%",
            "ml_probability": round(probability, 4),
            "ml_score": round(linear_score, 4),
            "ml_top_features": top_feature_summary
        }

        for name, value in feature_values.items():
            context_key = name if name.isidentifier() else name.replace(" ", "_")
            context[context_key] = round(value, 4)

        logger.debug(
            "ML rule evaluated: score={score:.3f}, probability={prob:.3f}, threshold={threshold}, triggered={triggered}",
            score=linear_score,
            prob=probability,
            threshold=model_config.threshold,
            triggered=triggered
        )

        return {
            "triggered": triggered,
            "probability": probability,
            "score": linear_score,
            "feature_values": feature_values,
            "contributions": contributions,
            "context": context
        }

    def _compute_feature_value(
        self,
        feature: MLFeature,
        patient: Dict[str, Any],
        conditions: List[Dict[str, Any]],
        observations: List[Dict[str, Any]]
    ) -> float:
        """Compute a feature value from patient data."""
        try:
            if feature.source == MLFeatureSource.AGE:
                return float(self._calculate_age(patient.get("birthDate"), feature.default))
            if feature.source == MLFeatureSource.CHRONIC_CONDITION_COUNT:
                return float(len(conditions))
            if feature.source == MLFeatureSource.ABNORMAL_OBSERVATION_COUNT:
                return float(self._count_abnormal_observations(observations))
            if feature.source == MLFeatureSource.HYPERTENSION_DIAGNOSIS:
                return 1.0 if self._has_hypertension(conditions) else 0.0
            if feature.source == MLFeatureSource.RECENT_SYSTOLIC_BP:
                systolic, _ = self._extract_recent_blood_pressure(observations)
                if systolic is not None:
                    return float(systolic)
            if feature.source == MLFeatureSource.RECENT_DIASTOLIC_BP:
                _, diastolic = self._extract_recent_blood_pressure(observations)
                if diastolic is not None:
                    return float(diastolic)
            if feature.source == MLFeatureSource.BMI:
                bmi = self._extract_bmi(observations)
                if bmi is not None:
                    return float(bmi)
        except Exception as exc:
            logger.debug(f"Failed to compute feature {feature.name}: {exc}")

        return float(feature.default)

    async def _get_patient_resource(self, request: CDSRequest) -> Optional[Dict[str, Any]]:
        """Retrieve patient resource from prefetch or FHIR server."""
        if request.prefetch and "patient" in request.prefetch:
            patient = request.prefetch["patient"]
            if isinstance(patient, dict) and patient.get("resourceType") == "Patient":
                return patient

        if not request.context.patientId:
            return None

        if not self.fhir_client:
            self.fhir_client = await get_default_fhir_client()

        try:
            return await self.fhir_client.read("Patient", request.context.patientId)
        except Exception as exc:
            logger.debug(f"Failed to fetch patient {request.context.patientId}: {exc}")
            return None

    async def _get_condition_resources(self, request: CDSRequest) -> List[Dict[str, Any]]:
        """Retrieve condition resources associated with the patient."""
        if request.prefetch and "conditions" in request.prefetch:
            bundle = request.prefetch["conditions"]
            if isinstance(bundle, dict) and bundle.get("entry"):
                return [e["resource"] for e in bundle["entry"] if e.get("resource")]

        if not request.context.patientId:
            return []

        if not self.fhir_client:
            self.fhir_client = await get_default_fhir_client()

        try:
            bundle = await self.fhir_client.search(
                "Condition",
                {"patient": f"Patient/{request.context.patientId}", "clinical-status": "active"}
            )
            if bundle.get("entry"):
                return [e["resource"] for e in bundle["entry"] if e.get("resource")]
        except Exception as exc:
            logger.debug(f"Failed to fetch conditions: {exc}")

        return []

    async def _get_observation_resources(self, request: CDSRequest) -> List[Dict[str, Any]]:
        """Retrieve observation resources for the patient."""
        if request.prefetch and "observations" in request.prefetch:
            bundle = request.prefetch["observations"]
            if isinstance(bundle, dict) and bundle.get("entry"):
                return [e["resource"] for e in bundle["entry"] if e.get("resource")]

        if not request.context.patientId:
            return []

        if not self.fhir_client:
            self.fhir_client = await get_default_fhir_client()

        try:
            bundle = await self.fhir_client.search(
                "Observation",
                {"patient": f"Patient/{request.context.patientId}", "_sort": "-date", "_count": "25"}
            )
            if bundle.get("entry"):
                return [e["resource"] for e in bundle["entry"] if e.get("resource")]
        except Exception as exc:
            logger.debug(f"Failed to fetch observations: {exc}")

        return []

    def _calculate_age(self, birth_date: Optional[str], default: float) -> float:
        """Calculate age in years from birthDate string."""
        if not birth_date:
            return default
        try:
            parts = birth_date.split("-")
            year = int(parts[0])
            month = int(parts[1]) if len(parts) > 1 else 1
            day = int(parts[2]) if len(parts) > 2 else 1
            birth = date(year, month, day)
            today = date.today()
            age = today.year - birth.year - int((today.month, today.day) < (birth.month, birth.day))
            return float(max(age, 0))
        except Exception as exc:
            logger.debug(f"Failed to calculate age from {birth_date}: {exc}")
            return default

    def _count_abnormal_observations(self, observations: List[Dict[str, Any]]) -> int:
        """Count observations flagged as abnormal."""
        abnormal_codes = {"H", "HH", "L", "LL"}
        count = 0
        for obs in observations:
            interpretations = obs.get("interpretation") or []
            for interp in interpretations:
                for coding in interp.get("coding", []):
                    if coding.get("code") in abnormal_codes:
                        count += 1
                        break
                else:
                    continue
                break
        return min(count, 10)

    def _has_hypertension(self, conditions: List[Dict[str, Any]]) -> bool:
        """Determine if patient has hypertension diagnosis."""
        hypertension_codes = {"I10", "38341003", "59621000"}
        for condition in conditions:
            codings = condition.get("code", {}).get("coding", [])
            for coding in codings:
                if coding.get("code") in hypertension_codes:
                    return True
            text = condition.get("code", {}).get("text", "")
            if text and "hypertension" in text.lower():
                return True
        return False

    def _extract_recent_blood_pressure(
        self,
        observations: List[Dict[str, Any]]
    ) -> Tuple[Optional[float], Optional[float]]:
        """Extract most recent systolic and diastolic blood pressure readings."""
        for obs in observations:
            if not self._resource_has_code(obs, {"85354-9", "55284-4"}):
                continue
            systolic = None
            diastolic = None
            for component in obs.get("component", []):
                code = self._extract_code(component.get("code", {}))
                value = component.get("valueQuantity", {}).get("value")
                if code == "8480-6":
                    systolic = value
                elif code == "8462-4":
                    diastolic = value
            if systolic is not None or diastolic is not None:
                return systolic, diastolic
        return None, None

    def _extract_bmi(self, observations: List[Dict[str, Any]]) -> Optional[float]:
        """Extract latest BMI value."""
        for obs in observations:
            if self._resource_has_code(obs, {"39156-5"}):
                value = obs.get("valueQuantity", {}).get("value")
                if value is not None:
                    return value
        return None

    def _resource_has_code(self, resource: Dict[str, Any], codes: set[str]) -> bool:
        """Check if a resource has any of the specified codes."""
        codings = resource.get("code", {}).get("coding", [])
        for coding in codings:
            if coding.get("code") in codes:
                return True
        return False

    def _extract_code(self, code_obj: Dict[str, Any]) -> Optional[str]:
        """Extract primary code from a coding object."""
        codings = code_obj.get("coding", []) if isinstance(code_obj, dict) else []
        if codings:
            return codings[0].get("code")
        return None

    def _logistic(self, value: float) -> float:
        """Stable logistic transformation."""
        try:
            return 1.0 / (1.0 + math.exp(-value))
        except OverflowError:
            return 0.0 if value < 0 else 1.0

    def _apply_template(
        self,
        template_value: Any,
        context: Dict[str, Any],
        rule_id: str
    ) -> Any:
        """Render string templates with context while tolerating missing keys."""
        if not isinstance(template_value, str):
            return template_value
        try:
            return template_value.format(**context)
        except KeyError as exc:
            logger.debug(
                "Rule {rule} missing context key '{key}' for template rendering",
                rule=rule_id,
                key=exc.args[0] if exc.args else "unknown"
            )
            return template_value

    async def _create_card_from_rule(
        self,
        rule: ClinicalRule,
        request: CDSRequest,
        context_data: Optional[Dict[str, Any]] = None
    ) -> Optional[CDSCard]:
        """Create a CDS Card from a rule template."""
        try:
            template = rule.card_template
            context = context_data or {}
            
            # Generate unique UUID for card
            card_id = hashlib.md5(
                f"{rule.id}:{request.hookInstance}".encode()
            ).hexdigest()
            
            card = CDSCard(
                uuid=card_id,
                summary=self._apply_template(template.get("summary", rule.name), context, rule.id),
                detail=self._apply_template(template.get("detail", rule.description), context, rule.id),
                indicator=template.get("indicator", IndicatorType.INFO),
                source=CDSSource(**template.get("source", {"label": "FHIR-MCP CDS"})),
                suggestions=None,
                links=None
            )
            
            # Add suggestions if present
            if "suggestions" in template:
                card.suggestions = [
                    CDSSuggestion(**s) for s in template["suggestions"]
                ]
            
            # Add links if present
            if "links" in template:
                card.links = [
                    CDSLink(**link) for link in template["links"]
                ]
            
            return card
        except Exception as e:
            logger.error(f"Error creating card from rule {rule.id}: {e}")
            return None
    
    async def evaluate_risk_score(
        self,
        patient_id: str,
        risk_type: str = "general"
    ) -> Dict[str, Any]:
        """
        Calculate risk scores for a patient.
        
        Args:
            patient_id: Patient ID
            risk_type: Type of risk (general, cardiac, diabetes, etc.)
            
        Returns:
            Risk assessment with score and factors
        """
        if not self.fhir_client:
            self.fhir_client = await get_default_fhir_client()
        
        try:
            # Fetch patient data
            patient = await self.fhir_client.read("Patient", patient_id)
            conditions = await self.fhir_client.search(
                "Condition",
                {"patient": f"Patient/{patient_id}", "clinical-status": "active"}
            )
            observations = await self.fhir_client.search(
                "Observation",
                {"patient": f"Patient/{patient_id}", "_sort": "-date", "_count": "50"}
            )
            
            # Calculate risk factors
            risk_factors = []
            risk_score = 0
            
            # Age factor
            if patient.get("birthDate"):
                from datetime import datetime
                birth_year = int(patient["birthDate"][:4])
                age = datetime.now().year - birth_year
                if age > 65:
                    risk_score += 10
                    risk_factors.append({"factor": "Age > 65", "weight": 10})
            
            # Chronic conditions
            if conditions.get("entry"):
                chronic_conditions = len(conditions["entry"])
                risk_score += min(chronic_conditions * 5, 30)
                risk_factors.append({
                    "factor": f"{chronic_conditions} chronic conditions",
                    "weight": min(chronic_conditions * 5, 30)
                })
            
            # Vital signs abnormalities
            if observations.get("entry"):
                for entry in observations["entry"][:10]:
                    obs = entry["resource"]
                    # Check for abnormal values
                    if obs.get("interpretation"):
                        for interp in obs["interpretation"]:
                            if interp.get("coding"):
                                for coding in interp["coding"]:
                                    if coding.get("code") in ["H", "HH", "L", "LL"]:
                                        risk_score += 2
                                        risk_factors.append({
                                            "factor": f"Abnormal {obs.get('code', {}).get('text', 'observation')}",
                                            "weight": 2
                                        })
                                        break
            
            # Normalize score to 0-100
            risk_score = min(risk_score, 100)
            
            # Determine risk level
            if risk_score < 30:
                risk_level = "low"
            elif risk_score < 60:
                risk_level = "moderate"
            else:
                risk_level = "high"
            
            return {
                "patientId": patient_id,
                "riskType": risk_type,
                "score": risk_score,
                "level": risk_level,
                "factors": risk_factors,
                "assessmentDate": datetime.now(timezone.utc).isoformat(),
                "recommendations": self._get_risk_recommendations(risk_level, risk_factors)
            }
            
        except Exception as e:
            logger.error(f"Error calculating risk score: {e}")
            raise FHIROperationError(f"Risk assessment failed: {str(e)}")
    
    def _get_risk_recommendations(
        self,
        risk_level: str,
        risk_factors: List[Dict[str, Any]]
    ) -> List[str]:
        """Generate recommendations based on risk assessment."""
        recommendations = []
        
        if risk_level == "high":
            recommendations.append("Schedule comprehensive health assessment")
            recommendations.append("Review all active medications")
            recommendations.append("Consider specialist referral")
        elif risk_level == "moderate":
            recommendations.append("Monitor vital signs regularly")
            recommendations.append("Review chronic disease management")
        else:
            recommendations.append("Continue routine preventive care")
        
        # Add factor-specific recommendations
        for factor in risk_factors:
            if "Age" in factor["factor"]:
                recommendations.append("Annual geriatric assessment recommended")
            if "chronic condition" in factor["factor"]:
                recommendations.append("Coordinate care across specialties")
            if "Abnormal" in factor["factor"]:
                recommendations.append("Follow up on abnormal findings")
        
        return list(set(recommendations))  # Remove duplicates


# Global CDS service instance
_cds_service: Optional[CDSService] = None


async def get_cds_service() -> CDSService:
    """Get or create the global CDS service instance."""
    global _cds_service
    if _cds_service is None:
        _cds_service = CDSService()
    return _cds_service
