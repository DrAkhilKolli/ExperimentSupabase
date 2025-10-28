"""
Phase 2: Financial & Administrative FHIR R4B Resource Schemas
This module contains input schemas for financial and administrative resources.

Resources covered (15 total):
- Account, ChargeItemDefinition, Contract, Coverage
- ExplanationOfBenefit, InsurancePlan, PaymentNotice, PaymentReconciliation
- EnrollmentRequest, EnrollmentResponse, VerificationResult
- SubstanceProtein, SubstanceNucleicAcid, SubstanceReferenceInformation, SubstanceSourceMaterial
"""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field


# ============================================================================
# Account Resource
# ============================================================================

class CreateAccountInput(BaseModel):
    """Input for creating an Account resource"""
    resourceType: Literal["Account"] = "Account"
    status: str = Field(..., description="active | inactive | entered-in-error | on-hold | unknown")
    type: Optional[Dict[str, Any]] = Field(None, description="E.g. patient, expense, depreciation")
    name: Optional[str] = Field(None, description="Human-readable label")
    subject: Optional[List[Dict[str, Any]]] = Field(None, description="The entity that caused the expenses")
    servicePeriod: Optional[Dict[str, Any]] = Field(None, description="Transaction window")
    coverage: Optional[List[Dict[str, Any]]] = Field(None, description="The party(s) that are responsible for covering")
    owner: Optional[Dict[str, Any]] = Field(None, description="Entity managing the Account")
    description: Optional[str] = Field(None, description="Explanation of purpose/use")
    guarantor: Optional[List[Dict[str, Any]]] = Field(None, description="The parties ultimately responsible for balancing")


class SearchAccountInput(BaseModel):
    """Input for searching Account resources"""
    identifier: Optional[str] = Field(None, description="Account identifier")
    status: Optional[str] = Field(None, description="Account status")
    type: Optional[str] = Field(None, description="Account type")
    name: Optional[str] = Field(None, description="Human-readable label")
    patient: Optional[str] = Field(None, description="The entity that caused the expenses")
    subject: Optional[str] = Field(None, description="The entity that caused the expenses")
    owner: Optional[str] = Field(None, description="Entity managing the Account")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# ChargeItemDefinition Resource
# ============================================================================

class CreateChargeItemDefinitionInput(BaseModel):
    """Input for creating a ChargeItemDefinition resource"""
    resourceType: Literal["ChargeItemDefinition"] = "ChargeItemDefinition"
    url: Optional[str] = Field(None, description="Canonical identifier for this charge item definition")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifier for the charge item definition")
    version: Optional[str] = Field(None, description="Business version of the charge item definition")
    title: Optional[str] = Field(None, description="Name for this charge item definition")
    status: str = Field(..., description="draft | active | retired | unknown")
    description: Optional[str] = Field(None, description="Natural language description")
    useContext: Optional[List[Dict[str, Any]]] = Field(None, description="The context that the content is intended to support")
    propertyGroup: Optional[List[Dict[str, Any]]] = Field(None, description="Group of properties which are applicable under the same conditions")
    applicability: Optional[List[Dict[str, Any]]] = Field(None, description="Whether or not the billing code is applicable")


class SearchChargeItemDefinitionInput(BaseModel):
    """Input for searching ChargeItemDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the charge item definition")
    identifier: Optional[str] = Field(None, description="External identifier for the charge item definition")
    version: Optional[str] = Field(None, description="Business version of the charge item definition")
    title: Optional[str] = Field(None, description="The human-friendly name of the charge item definition")
    status: Optional[str] = Field(None, description="The current status of the charge item definition")
    description: Optional[str] = Field(None, description="The description of the charge item definition")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# Contract Resource
# ============================================================================

class CreateContractInput(BaseModel):
    """Input for creating a Contract resource"""
    resourceType: Literal["Contract"] = "Contract"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Contract number")
    status: Optional[str] = Field(None, description="amended | appended | cancelled | disputed | entered-in-error | executable +")
    legalState: Optional[Dict[str, Any]] = Field(None, description="Negotiation status")
    instantiatesCanonical: Optional[Dict[str, Any]] = Field(None, description="Source Contract Definition")
    instantiatesUri: Optional[str] = Field(None, description="External Contract Definition")
    contentDerivative: Optional[Dict[str, Any]] = Field(None, description="Content derived from the basal information")
    issued: Optional[str] = Field(None, description="When this Contract was issued")
    applies: Optional[Dict[str, Any]] = Field(None, description="Effective time")
    subject: Optional[List[Dict[str, Any]]] = Field(None, description="Contract Target Entity")
    authority: Optional[List[Dict[str, Any]]] = Field(None, description="Authority under which this Contract has standing")
    type: Optional[Dict[str, Any]] = Field(None, description="Legal instrument category")
    subType: Optional[List[Dict[str, Any]]] = Field(None, description="Subtype within the context of type")
    term: Optional[List[Dict[str, Any]]] = Field(None, description="Contract Term List")


class SearchContractInput(BaseModel):
    """Input for searching Contract resources"""
    identifier: Optional[str] = Field(None, description="The identity of the contract")
    status: Optional[str] = Field(None, description="The status of the contract")
    subject: Optional[str] = Field(None, description="The identity of the subject of the contract")
    patient: Optional[str] = Field(None, description="The identity of the subject of the contract (if a patient)")
    authority: Optional[str] = Field(None, description="The authority of the contract")
    instantiates: Optional[str] = Field(None, description="A source definition of the contract")
    issued: Optional[str] = Field(None, description="The date/time the contract was issued")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# Coverage Resource
# ============================================================================

class CreateCoverageInput(BaseModel):
    """Input for creating a Coverage resource"""
    resourceType: Literal["Coverage"] = "Coverage"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business Identifier for the coverage")
    status: str = Field(..., description="active | cancelled | draft | entered-in-error")
    type: Optional[Dict[str, Any]] = Field(None, description="Coverage category such as medical or accident")
    policyHolder: Optional[Dict[str, Any]] = Field(None, description="Owner of the policy")
    subscriber: Optional[Dict[str, Any]] = Field(None, description="Subscriber to the policy")
    subscriberId: Optional[str] = Field(None, description="ID assigned to the subscriber")
    beneficiary: Dict[str, Any] = Field(..., description="Plan beneficiary")
    dependent: Optional[str] = Field(None, description="Dependent number")
    relationship: Optional[Dict[str, Any]] = Field(None, description="Beneficiary relationship to the subscriber")
    period: Optional[Dict[str, Any]] = Field(None, description="Coverage start and end dates")
    payor: List[Dict[str, Any]] = Field(..., description="Issuer of the policy")
    class_: Optional[List[Dict[str, Any]]] = Field(None, alias="class", description="Additional coverage classifications")
    order: Optional[int] = Field(None, description="Relative order of the coverage")
    network: Optional[str] = Field(None, description="Insurer network")


class SearchCoverageInput(BaseModel):
    """Input for searching Coverage resources"""
    identifier: Optional[str] = Field(None, description="The primary identifier of the insured and the coverage")
    status: Optional[str] = Field(None, description="The status of the Coverage")
    type: Optional[str] = Field(None, description="The kind of coverage")
    subscriber: Optional[str] = Field(None, description="Reference to the subscriber")
    beneficiary: Optional[str] = Field(None, description="Covered party")
    patient: Optional[str] = Field(None, description="Retrieve coverages for a patient")
    payor: Optional[str] = Field(None, description="The identity of the insurer or party paying for services")
    policy_holder: Optional[str] = Field(None, alias="policy-holder", description="Reference to the policyholder")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# ExplanationOfBenefit Resource
# ============================================================================

class CreateExplanationOfBenefitInput(BaseModel):
    """Input for creating an ExplanationOfBenefit resource"""
    resourceType: Literal["ExplanationOfBenefit"] = "ExplanationOfBenefit"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business Identifier for the resource")
    status: str = Field(..., description="active | cancelled | draft | entered-in-error")
    type: Dict[str, Any] = Field(..., description="Category or discipline")
    subType: Optional[Dict[str, Any]] = Field(None, description="More granular claim type")
    use: str = Field(..., description="claim | preauthorization | predetermination")
    patient: Dict[str, Any] = Field(..., description="The recipient of the products and services")
    billablePeriod: Optional[Dict[str, Any]] = Field(None, description="Relevant time frame for the claim")
    created: str = Field(..., description="Response creation date")
    enterer: Optional[Dict[str, Any]] = Field(None, description="Author of the claim")
    insurer: Dict[str, Any] = Field(..., description="Party responsible for reimbursement")
    provider: Dict[str, Any] = Field(..., description="Party responsible for the claim")
    priority: Optional[Dict[str, Any]] = Field(None, description="Desired processing urgency")
    outcome: str = Field(..., description="queued | complete | error | partial")
    insurance: List[Dict[str, Any]] = Field(..., description="Patient insurance information")
    item: Optional[List[Dict[str, Any]]] = Field(None, description="Product or service provided")
    total: Optional[List[Dict[str, Any]]] = Field(None, description="Adjudication totals")


class SearchExplanationOfBenefitInput(BaseModel):
    """Input for searching ExplanationOfBenefit resources"""
    identifier: Optional[str] = Field(None, description="The business identifier of the Explanation of Benefit")
    status: Optional[str] = Field(None, description="Status of the instance")
    patient: Optional[str] = Field(None, description="The reference to the patient")
    created: Optional[str] = Field(None, description="The creation date for the EOB")
    enterer: Optional[str] = Field(None, description="The party responsible for the entry of the Claim")
    provider: Optional[str] = Field(None, description="The reference to the provider")
    claim: Optional[str] = Field(None, description="The reference to the claim")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# InsurancePlan Resource
# ============================================================================

class CreateInsurancePlanInput(BaseModel):
    """Input for creating an InsurancePlan resource"""
    resourceType: Literal["InsurancePlan"] = "InsurancePlan"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business Identifier for Product")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    type: Optional[List[Dict[str, Any]]] = Field(None, description="Kind of product")
    name: Optional[str] = Field(None, description="Official name")
    alias: Optional[List[str]] = Field(None, description="Alternate names")
    period: Optional[Dict[str, Any]] = Field(None, description="When the product is available")
    ownedBy: Optional[Dict[str, Any]] = Field(None, description="Plan issuer")
    administeredBy: Optional[Dict[str, Any]] = Field(None, description="Product administrator")
    coverageArea: Optional[List[Dict[str, Any]]] = Field(None, description="Where product applies")
    contact: Optional[List[Dict[str, Any]]] = Field(None, description="Contact for the product")
    endpoint: Optional[List[Dict[str, Any]]] = Field(None, description="Technical endpoint")
    network: Optional[List[Dict[str, Any]]] = Field(None, description="What networks are Included")
    coverage: Optional[List[Dict[str, Any]]] = Field(None, description="Coverage details")
    plan: Optional[List[Dict[str, Any]]] = Field(None, description="Plan details")


class SearchInsurancePlanInput(BaseModel):
    """Input for searching InsurancePlan resources"""
    identifier: Optional[str] = Field(None, description="A product identifier")
    status: Optional[str] = Field(None, description="The status of the insurance plan")
    name: Optional[str] = Field(None, description="A portion of the product name")
    type: Optional[str] = Field(None, description="A type of coverage")
    owned_by: Optional[str] = Field(None, alias="owned-by", description="An organization which administer this insurance plan")
    administered_by: Optional[str] = Field(None, alias="administered-by", description="An organization which administers the plan")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# PaymentNotice Resource
# ============================================================================

class CreatePaymentNoticeInput(BaseModel):
    """Input for creating a PaymentNotice resource"""
    resourceType: Literal["PaymentNotice"] = "PaymentNotice"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business Identifier for the payment notice")
    status: str = Field(..., description="active | cancelled | draft | entered-in-error")
    request: Optional[Dict[str, Any]] = Field(None, description="Request reference")
    response: Optional[Dict[str, Any]] = Field(None, description="Response reference")
    created: str = Field(..., description="Creation date")
    provider: Optional[Dict[str, Any]] = Field(None, description="Responsible practitioner")
    payment: Dict[str, Any] = Field(..., description="Payment reference")
    paymentDate: Optional[str] = Field(None, description="Payment or clearing date")
    payee: Optional[Dict[str, Any]] = Field(None, description="Party being paid")
    recipient: Dict[str, Any] = Field(..., description="Party being notified")
    amount: Dict[str, Any] = Field(..., description="Monetary amount of the payment")
    paymentStatus: Optional[Dict[str, Any]] = Field(None, description="Issued or cleared Status of the payment")


class SearchPaymentNoticeInput(BaseModel):
    """Input for searching PaymentNotice resources"""
    identifier: Optional[str] = Field(None, description="The business identifier of the notice")
    status: Optional[str] = Field(None, description="The status of the payment notice")
    request: Optional[str] = Field(None, description="The Claim")
    response: Optional[str] = Field(None, description="The ClaimResponse")
    created: Optional[str] = Field(None, description="Creation date filer")
    provider: Optional[str] = Field(None, description="The reference to the provider")
    payment: Optional[str] = Field(None, description="The reference to the payment")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# PaymentReconciliation Resource
# ============================================================================

class CreatePaymentReconciliationInput(BaseModel):
    """Input for creating a PaymentReconciliation resource"""
    resourceType: Literal["PaymentReconciliation"] = "PaymentReconciliation"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business Identifier for a payment reconciliation")
    status: str = Field(..., description="active | cancelled | draft | entered-in-error")
    period: Optional[Dict[str, Any]] = Field(None, description="Period covered")
    created: str = Field(..., description="Creation date")
    paymentIssuer: Optional[Dict[str, Any]] = Field(None, description="Party generating payment")
    request: Optional[Dict[str, Any]] = Field(None, description="Reference to requesting resource")
    requestor: Optional[Dict[str, Any]] = Field(None, description="Responsible practitioner")
    outcome: Optional[str] = Field(None, description="queued | complete | error | partial")
    disposition: Optional[str] = Field(None, description="Disposition message")
    paymentDate: str = Field(..., description="When payment issued")
    paymentAmount: Dict[str, Any] = Field(..., description="Total amount of Payment")
    paymentIdentifier: Optional[Dict[str, Any]] = Field(None, description="Business identifier for the payment")
    detail: Optional[List[Dict[str, Any]]] = Field(None, description="Settlement particulars")
    formCode: Optional[Dict[str, Any]] = Field(None, description="Printed form identifier")
    processNote: Optional[List[Dict[str, Any]]] = Field(None, description="Note concerning processing")


class SearchPaymentReconciliationInput(BaseModel):
    """Input for searching PaymentReconciliation resources"""
    identifier: Optional[str] = Field(None, description="The business identifier of the ExplanationOfBenefit")
    status: Optional[str] = Field(None, description="The status of the payment reconciliation")
    created: Optional[str] = Field(None, description="The creation date")
    disposition: Optional[str] = Field(None, description="The contents of the disposition message")
    payment_issuer: Optional[str] = Field(None, alias="payment-issuer", description="The organization which generated this resource")
    request: Optional[str] = Field(None, description="The reference to the claim")
    requestor: Optional[str] = Field(None, description="The reference to the provider who submitted the claim")
    outcome: Optional[str] = Field(None, description="The processing outcome")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# EnrollmentRequest Resource
# ============================================================================

class CreateEnrollmentRequestInput(BaseModel):
    """Input for creating an EnrollmentRequest resource"""
    resourceType: Literal["EnrollmentRequest"] = "EnrollmentRequest"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business Identifier")
    status: Optional[str] = Field(None, description="active | cancelled | draft | entered-in-error")
    created: Optional[str] = Field(None, description="Creation date")
    insurer: Optional[Dict[str, Any]] = Field(None, description="Target")
    provider: Optional[Dict[str, Any]] = Field(None, description="Responsible practitioner")
    candidate: Optional[Dict[str, Any]] = Field(None, description="The subject to be enrolled")
    coverage: Optional[Dict[str, Any]] = Field(None, description="Insurance information")


class SearchEnrollmentRequestInput(BaseModel):
    """Input for searching EnrollmentRequest resources"""
    identifier: Optional[str] = Field(None, description="The business identifier of the Enrollment")
    status: Optional[str] = Field(None, description="The status of the enrollment")
    patient: Optional[str] = Field(None, description="The party to be enrolled")
    subject: Optional[str] = Field(None, description="The party to be enrolled")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# EnrollmentResponse Resource
# ============================================================================

class CreateEnrollmentResponseInput(BaseModel):
    """Input for creating an EnrollmentResponse resource"""
    resourceType: Literal["EnrollmentResponse"] = "EnrollmentResponse"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business Identifier")
    status: Optional[str] = Field(None, description="active | cancelled | draft | entered-in-error")
    request: Optional[Dict[str, Any]] = Field(None, description="Claim reference")
    outcome: Optional[str] = Field(None, description="queued | complete | error | partial")
    disposition: Optional[str] = Field(None, description="Disposition Message")
    created: Optional[str] = Field(None, description="Creation date")
    organization: Optional[Dict[str, Any]] = Field(None, description="Insurer")
    requestProvider: Optional[Dict[str, Any]] = Field(None, description="Responsible practitioner")


class SearchEnrollmentResponseInput(BaseModel):
    """Input for searching EnrollmentResponse resources"""
    identifier: Optional[str] = Field(None, description="The business identifier")
    status: Optional[str] = Field(None, description="The status of the enrollment response")
    request: Optional[str] = Field(None, description="The reference to the enrollment request")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# VerificationResult Resource
# ============================================================================

class CreateVerificationResultInput(BaseModel):
    """Input for creating a VerificationResult resource"""
    resourceType: Literal["VerificationResult"] = "VerificationResult"
    target: Optional[List[Dict[str, Any]]] = Field(None, description="A resource that was validated")
    targetLocation: Optional[List[str]] = Field(None, description="The fhirpath location(s) within the resource")
    need: Optional[Dict[str, Any]] = Field(None, description="none | initial | periodic")
    status: str = Field(..., description="attested | validated | in-process | req-revalid | val-fail | reval-fail")
    statusDate: Optional[str] = Field(None, description="When the validation status was updated")
    validationType: Optional[Dict[str, Any]] = Field(None, description="nothing | primary | multiple")
    validationProcess: Optional[List[Dict[str, Any]]] = Field(None, description="The primary process by which the target is validated")
    frequency: Optional[Dict[str, Any]] = Field(None, description="Frequency of revalidation")
    lastPerformed: Optional[str] = Field(None, description="The date/time validation was last completed")
    nextScheduled: Optional[str] = Field(None, description="The date when target is next validated, if appropriate")
    failureAction: Optional[Dict[str, Any]] = Field(None, description="fatal | warn | rec-only | none")
    primarySource: Optional[List[Dict[str, Any]]] = Field(None, description="Information about the primary source(s)")
    attestation: Optional[Dict[str, Any]] = Field(None, description="Information about the entity attesting to information")
    validator: Optional[List[Dict[str, Any]]] = Field(None, description="Information about the entity validating information")


class SearchVerificationResultInput(BaseModel):
    """Input for searching VerificationResult resources"""
    target: Optional[str] = Field(None, description="A resource that was validated")
    status: Optional[str] = Field(None, description="The validation status")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# SubstanceProtein Resource
# ============================================================================

class CreateSubstanceProteinInput(BaseModel):
    """Input for creating a SubstanceProtein resource"""
    resourceType: Literal["SubstanceProtein"] = "SubstanceProtein"
    sequenceType: Optional[Dict[str, Any]] = Field(None, description="The SubstanceProtein descriptive elements")
    numberOfSubunits: Optional[int] = Field(None, description="Number of linear sequences of amino acids")
    disulfideLinkage: Optional[List[str]] = Field(None, description="The disulphide bond between two cysteine residues")
    subunit: Optional[List[Dict[str, Any]]] = Field(None, description="Subunit(s) that constitute the substance")


class SearchSubstanceProteinInput(BaseModel):
    """Input for searching SubstanceProtein resources"""
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# SubstanceNucleicAcid Resource
# ============================================================================

class CreateSubstanceNucleicAcidInput(BaseModel):
    """Input for creating a SubstanceNucleicAcid resource"""
    resourceType: Literal["SubstanceNucleicAcid"] = "SubstanceNucleicAcid"
    sequenceType: Optional[Dict[str, Any]] = Field(None, description="The type of the sequence")
    numberOfSubunits: Optional[int] = Field(None, description="The number of linear sequences of nucleotides")
    areaOfHybridisation: Optional[str] = Field(None, description="The area of hybridisation")
    oligoNucleotideType: Optional[Dict[str, Any]] = Field(None, description="The type of the nucleotide")
    subunit: Optional[List[Dict[str, Any]]] = Field(None, description="Subunits are listed in order of decreasing length")


class SearchSubstanceNucleicAcidInput(BaseModel):
    """Input for searching SubstanceNucleicAcid resources"""
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# SubstanceReferenceInformation Resource
# ============================================================================

class CreateSubstanceReferenceInformationInput(BaseModel):
    """Input for creating a SubstanceReferenceInformation resource"""
    resourceType: Literal["SubstanceReferenceInformation"] = "SubstanceReferenceInformation"
    comment: Optional[str] = Field(None, description="Todo")
    gene: Optional[List[Dict[str, Any]]] = Field(None, description="Todo")
    geneElement: Optional[List[Dict[str, Any]]] = Field(None, description="Todo")
    target: Optional[List[Dict[str, Any]]] = Field(None, description="Todo")


class SearchSubstanceReferenceInformationInput(BaseModel):
    """Input for searching SubstanceReferenceInformation resources"""
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# SubstanceSourceMaterial Resource
# ============================================================================

class CreateSubstanceSourceMaterialInput(BaseModel):
    """Input for creating a SubstanceSourceMaterial resource"""
    resourceType: Literal["SubstanceSourceMaterial"] = "SubstanceSourceMaterial"
    sourceMaterialClass: Optional[Dict[str, Any]] = Field(None, description="General high level classification")
    sourceMaterialType: Optional[Dict[str, Any]] = Field(None, description="The type of the source material")
    sourceMaterialState: Optional[Dict[str, Any]] = Field(None, description="The state of the source material")
    organismId: Optional[Dict[str, Any]] = Field(None, description="The unique identifier associated with the source material")
    organismName: Optional[str] = Field(None, description="The organism accepted Scientific name")
    parentSubstanceId: Optional[List[Dict[str, Any]]] = Field(None, description="The parent of the herbal drug Ginkgo biloba")
    parentSubstanceName: Optional[List[str]] = Field(None, description="The parent substance of the Herbal Drug")
    countryOfOrigin: Optional[List[Dict[str, Any]]] = Field(None, description="The country where the plant material is harvested")
    geographicalLocation: Optional[List[str]] = Field(None, description="The place/region where the plant is harvested")
    developmentStage: Optional[Dict[str, Any]] = Field(None, description="Stage of life for animals")
    fractionDescription: Optional[List[Dict[str, Any]]] = Field(None, description="Many complex materials are fractions")
    organism: Optional[Dict[str, Any]] = Field(None, description="This subclause describes the organism")
    partDescription: Optional[List[Dict[str, Any]]] = Field(None, description="To do")


class SearchSubstanceSourceMaterialInput(BaseModel):
    """Input for searching SubstanceSourceMaterial resources"""
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")
