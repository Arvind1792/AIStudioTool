# # from enum import Enum
# # from pydantic import BaseModel, Field, conint

# # class Gender(str, Enum):
# #     male = "male"
# #     female = "female"
# #     other = "other"
# #     prefer_not_to_say = "prefer_not_to_say"

# # class UserProfileIn(BaseModel):
# #     name: str = Field(min_length=1, max_length=100)
# #     age: conint(ge=0, le=120)  # type: ignore
# #     gender: Gender

# # class UserProfileOut(BaseModel):
# #     userId: str
# #     name: str
# #     age: int
# #     gender: Gender
# #     createdAt: str
# #     updatedAt: str


# # from enum import Enum
# # from pydantic import BaseModel, Field
# # from typing import Optional, List


# # # ─── Shared ───────────────────────────────────────────────────────────────────

# # class BlipType(str, Enum):
# #     technique = "technique"
# #     tool = "tool"
# #     platform = "platform"
# #     language_framework = "language_framework"

# # class Reference(BaseModel):
# #     title: str = Field(min_length=1, max_length=200)
# #     url: Optional[str] = None
# #     description: Optional[str] = None


# # # ─── Techniques ───────────────────────────────────────────────────────────────

# # class TechniqueBlipIn(BaseModel):
# #     title: str = Field(min_length=1, max_length=200)
# #     techniqueOverview: Optional[str] = None
# #     useCases: Optional[str] = None
# #     architectureAndComponents: Optional[str] = None
# #     strengths: Optional[str] = None
# #     limitations: Optional[str] = None
# #     operationalConsiderations: Optional[str] = None
# #     securityImplications: Optional[str] = None
# #     references: List[Reference] = Field(min_length=1)  # MANDATORY

# # class TechniqueBlipOut(TechniqueBlipIn):
# #     blipId: str
# #     blipType: BlipType = BlipType.technique
# #     createdAt: str
# #     updatedAt: str


# # # ─── Tools ────────────────────────────────────────────────────────────────────

# # class ToolBlipIn(BaseModel):
# #     title: str = Field(min_length=1, max_length=200)
# #     productOverview: Optional[str] = None
# #     technicalCapabilities: Optional[str] = None
# #     architectureNotes: Optional[str] = None
# #     modelSupportDetails: Optional[str] = None
# #     integrationDetails: Optional[str] = None
# #     securityAndCompliance: Optional[str] = None
# #     operationalConsiderations: Optional[str] = None
# #     knownLimitations: Optional[str] = None
# #     alternativesAndComparison: Optional[str] = None
# #     references: List[Reference] = Field(min_length=1)  # MANDATORY

# # class ToolBlipOut(ToolBlipIn):
# #     blipId: str
# #     blipType: BlipType = BlipType.tool
# #     createdAt: str
# #     updatedAt: str


# # # ─── Platforms ────────────────────────────────────────────────────────────────

# # class PlatformBlipIn(BaseModel):
# #     title: str = Field(min_length=1, max_length=200)
# #     platformOverview: Optional[str] = None
# #     architectureAndComponents: Optional[str] = None
# #     scalabilityAndAvailability: Optional[str] = None
# #     securityModel: Optional[str] = None
# #     costModelDetails: Optional[str] = None
# #     operationalComplexity: Optional[str] = None
# #     complianceAndCertifications: Optional[str] = None
# #     vendorLockInAssessment: Optional[str] = None
# #     references: List[Reference] = Field(min_length=1)  # MANDATORY

# # class PlatformBlipOut(PlatformBlipIn):
# #     blipId: str
# #     blipType: BlipType = BlipType.platform
# #     createdAt: str
# #     updatedAt: str


# # # ─── Languages & Frameworks ───────────────────────────────────────────────────

# # class LanguageFrameworkBlipIn(BaseModel):
# #     title: str = Field(min_length=1, max_length=200)
# #     languageOverview: Optional[str] = None
# #     keyFeatures: Optional[str] = None
# #     ecosystemAndTooling: Optional[str] = None
# #     performanceConsiderations: Optional[str] = None
# #     scalability: Optional[str] = None
# #     securityConsiderations: Optional[str] = None
# #     communityAndSupport: Optional[str] = None
# #     alternatives: Optional[str] = None
# #     references: List[Reference] = Field(min_length=1)  # MANDATORY

# # class LanguageFrameworkBlipOut(LanguageFrameworkBlipIn):
# #     blipId: str
# #     blipType: BlipType = BlipType.language_framework
# #     createdAt: str
# #     updatedAt: str


# # # ─── Union types (useful for generic endpoints) ───────────────────────────────

# # from typing import Union, Annotated

# # BlipIn = Annotated[
# #     Union[TechniqueBlipIn, ToolBlipIn, PlatformBlipIn, LanguageFrameworkBlipIn],
# #     Field(discriminator=None)
# # ]

# # BlipOut = Union[TechniqueBlipOut, ToolBlipOut, PlatformBlipOut, LanguageFrameworkBlipOut]

# # class SearchRequest(BaseModel):
# #     query: str = Field(min_length=1, max_length=500)
# #     blip_type: Optional[str] = None  # "technique", "tool", "platform", "language_framework"




# from enum import Enum
# from typing import Optional, List
# from pydantic import BaseModel, Field


# # ─── Enums ────────────────────────────────────────────────────────────────────

# class QuadrantType(str, Enum):
#     techniques = "techniques"
#     tools = "tools"
#     platforms = "platforms"
#     languages_and_frameworks = "languagesAndFrameworks"


# class Ring(str, Enum):
#     adopt = "Adopt"
#     trial = "Trial"
#     assess = "Assess"
#     hold = "Hold"


# # Add "review" to Status enum
# class Status(str, Enum):
#     pending = "pending"
#     review = "review"
#     published = "published"
#     rejected = "rejected"


# # ─── Blip Bodies (nested inside main doc) ────────────────────────────────────

# class TechniqueBlip(BaseModel):
#     title: str = Field(min_length=1, max_length=200)
#     ring: Ring
#     techniqueOverview: Optional[str] = None
#     useCases: Optional[str] = None
#     architectureAndComponents: Optional[str] = None
#     strengths: Optional[str] = None
#     limitations: Optional[str] = None
#     operationalConsiderations: Optional[str] = None
#     securityImplications: Optional[str] = None
#     references: List[str] = Field(min_length=1)  # MANDATORY - plain URLs


# class ToolBlip(BaseModel):
#     title: str = Field(min_length=1, max_length=200)
#     ring: Ring
#     productOverview: Optional[str] = None
#     technicalCapabilities: Optional[str] = None
#     architectureNotes: Optional[str] = None
#     modelSupportDetails: Optional[str] = None
#     integrationDetails: Optional[str] = None
#     securityAndCompliance: Optional[str] = None
#     operationalConsiderations: Optional[str] = None
#     knownLimitations: Optional[str] = None
#     alternativesAndComparison: Optional[str] = None
#     references: List[str] = Field(min_length=1)  # MANDATORY - plain URLs


# class PlatformBlip(BaseModel):
#     title: str = Field(min_length=1, max_length=200)
#     ring: Ring
#     platformOverview: Optional[str] = None
#     architectureAndComponents: Optional[str] = None
#     scalabilityAndAvailability: Optional[str] = None
#     securityModel: Optional[str] = None
#     costModelDetails: Optional[str] = None
#     operationalComplexity: Optional[str] = None
#     complianceAndCertifications: Optional[str] = None
#     vendorLockInAssessment: Optional[str] = None
#     references: List[str] = Field(min_length=1)  # MANDATORY - plain URLs


# class LanguageFrameworkBlip(BaseModel):
#     title: str = Field(min_length=1, max_length=200)
#     ring: Ring
#     languageOverview: Optional[str] = None
#     keyFeatures: Optional[List[str]] = None
#     ecosystemAndTooling: Optional[str] = None
#     performanceConsiderations: Optional[str] = None
#     scalability: Optional[str] = None
#     securityConsiderations: Optional[str] = None
#     communityAndSupport: Optional[str] = None
#     alternatives: Optional[str] = None
#     references: List[str] = Field(min_length=1)  # MANDATORY - plain URLs


# # ─── Top-level Document (In) ──────────────────────────────────────────────────

# class RadarDocIn(BaseModel):
#     projectId: str = Field(min_length=1, max_length=100)
#     projectName: str = Field(min_length=1, max_length=200)
#     projectDescription: Optional[str] = None
#     quadrantType: QuadrantType
#     blips: dict  # validated per quadrant in the endpoint
#     createdBy: Optional[str] = None
#     point_of_contact: Optional[List[str]] = None


# # ─── Top-level Document (Out) ─────────────────────────────────────────────────

# class RadarDocOut(BaseModel):
#     id: str
#     partitionKey: str
#     quadrantType: QuadrantType
#     title: str
#     blips: dict
#     projectName: str
#     projectDescription: Optional[str] = None
#     createdBy: Optional[str] = None
#     updatedBy: Optional[str] = None
#     point_of_contact: Optional[List[str]] = None
#     status: Status
#     createdAt: str
#     updatedAt: str


# # ─── Search ───────────────────────────────────────────────────────────────────

# class SearchRequest(BaseModel):
#     query: str = Field(min_length=1, max_length=500)
#     quadrant_type: Optional[str] = None
#     top: int = 5



from pydantic import BaseModel, Field, field_validator, model_validator
from enum import Enum
from typing import Optional, List


class QuadrantType(str, Enum):
    techniques = "techniques"
    tools = "tools"
    platforms = "platforms"
    languages_and_frameworks = "languagesAndFrameworks"


class Ring(str, Enum):
    adopt = "Adopt"
    trial = "Trial"
    assess = "Assess"
    hold = "Hold"


class Status(str, Enum):
    pending = "pending"
    review = "review"
    published = "published"
    rejected = "rejected"


# ─── Shared validator ─────────────────────────────────────────────────────────

PLACEHOLDER_VALUES = {"something", "tbd", "n/a", "test", "na", "none", "todo", "placeholder"}

def _validate_no_placeholder(v: Optional[str], field_name: str) -> Optional[str]:
    if v and v.strip().lower() in PLACEHOLDER_VALUES:
        raise ValueError(f"'{field_name}' contains a placeholder value. Provide real content.")
    return v

def _validate_references(refs: List[str]) -> List[str]:
    for ref in refs:
        if not ref.strip().startswith("http"):
            raise ValueError(f"Each reference must be a valid URL starting with 'http': '{ref}'")
    return refs

def _validate_min_length(v: Optional[str], field_name: str, min_words: int = 5) -> Optional[str]:
    if v and len(v.strip().split()) < min_words:
        raise ValueError(f"'{field_name}' is too short. Provide at least {min_words} words.")
    return v


# ─── Technique Blip ───────────────────────────────────────────────────────────

class TechniqueBlip(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    ring: Ring
    overview: str = Field(min_length=20)                    # required, min 20 chars
    benefits: str = Field(min_length=20)                    # required
    tradeOffsAndRisks: str = Field(min_length=20)           # required
    detailedDescription: Optional[str] = None
    architecturalGuidelines: Optional[str] = None
    implementationConsiderations: Optional[str] = None
    antiPatterns: Optional[str] = None
    references: List[str] = Field(min_length=1)

    @field_validator("references")
    @classmethod
    def validate_references(cls, v): return _validate_references(v)

    @field_validator("overview", "benefits", "tradeOffsAndRisks")
    @classmethod
    def validate_no_placeholder(cls, v, info):
        return _validate_no_placeholder(v, info.field_name)


# ─── Tool Blip ────────────────────────────────────────────────────────────────

class ToolBlip(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    ring: Ring
    productOverview: str = Field(min_length=20)             # required
    technicalCapabilities: str = Field(min_length=20)       # required
    knownLimitations: str = Field(min_length=20)            # required
    architectureNotes: Optional[str] = None
    modelSupportDetails: Optional[str] = None
    integrationDetails: Optional[str] = None
    securityAndCompliance: Optional[str] = None
    operationalConsiderations: Optional[str] = None
    alternativesAndComparison: Optional[str] = None
    references: List[str] = Field(min_length=1)

    @field_validator("references")
    @classmethod
    def validate_references(cls, v): return _validate_references(v)

    @field_validator("productOverview", "technicalCapabilities", "knownLimitations")
    @classmethod
    def validate_no_placeholder(cls, v, info):
        return _validate_no_placeholder(v, info.field_name)


# ─── Platform Blip ────────────────────────────────────────────────────────────

class PlatformBlip(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    ring: Ring
    platformOverview: str = Field(min_length=20)            # required
    scalabilityAndAvailability: str = Field(min_length=20)  # required
    securityModel: str = Field(min_length=20)               # required
    architectureAndComponents: Optional[str] = None
    costModelDetails: Optional[str] = None
    operationalComplexity: Optional[str] = None
    complianceAndCertifications: Optional[str] = None
    vendorLockInAssessment: Optional[str] = None
    references: List[str] = Field(min_length=1)

    @field_validator("references")
    @classmethod
    def validate_references(cls, v): return _validate_references(v)

    @field_validator("platformOverview", "scalabilityAndAvailability", "securityModel")
    @classmethod
    def validate_no_placeholder(cls, v, info):
        return _validate_no_placeholder(v, info.field_name)


# ─── Language & Framework Blip ────────────────────────────────────────────────

class LanguageFrameworkBlip(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    ring: Ring
    languageOverview: str = Field(min_length=20)            # required
    ecosystemAndTooling: str = Field(min_length=20)         # required
    keyFeatures: List[str] = Field(min_length=3)            # required, at least 3
    runtimeAndExecutionModel: Optional[str] = None
    backwardCompatibility: Optional[str] = None
    migrationGuidance: Optional[str] = None
    knownChallenges: Optional[List[str]] = None
    references: List[str] = Field(min_length=1)

    @field_validator("references")
    @classmethod
    def validate_references(cls, v): return _validate_references(v)

    @field_validator("languageOverview", "ecosystemAndTooling")
    @classmethod
    def validate_no_placeholder(cls, v, info):
        return _validate_no_placeholder(v, info.field_name)

    @field_validator("keyFeatures")
    @classmethod
    def validate_key_features(cls, v):
        if any(f.strip().lower() in PLACEHOLDER_VALUES for f in v):
            raise ValueError("keyFeatures contains placeholder values. Provide real content.")
        return v


# ─── Document wrappers ────────────────────────────────────────────────────────

class TechniqueDocIn(BaseModel):
    projectId: str = Field(min_length=1, max_length=100)
    projectName: str = Field(min_length=1, max_length=200)
    projectDescription: str = Field(min_length=10)          # ✅ required
    quadrantType: QuadrantType = QuadrantType.techniques
    blips: TechniqueBlip
    createdBy: str = Field(min_length=1, max_length=200)    # ✅ required
    point_of_contact: Optional[List[str]] = None
     # ✅ Handle agent sending point_of_contact as a JSON string
    @field_validator("point_of_contact", mode="before")
    @classmethod
    def parse_point_of_contact(cls, v):
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                return [v]  # treat as single item list
        return v
    # Add this to TechniqueBlip, ToolBlip, PlatformBlip, LanguageFrameworkBlip
    @field_validator("references", mode="before")
    @classmethod
    def parse_references(cls, v):
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                return [v]  # treat as single URL
        return v


class ToolDocIn(BaseModel):
    projectId: str = Field(min_length=1, max_length=100)
    projectName: str = Field(min_length=1, max_length=200)
    projectDescription: str = Field(min_length=10)          # ✅ required
    quadrantType: QuadrantType = QuadrantType.tools
    blips: ToolBlip
    createdBy: str = Field(min_length=1, max_length=200)    # ✅ required
    point_of_contact: Optional[List[str]] = None
    # ✅ Handle agent sending point_of_contact as a JSON string
    @field_validator("point_of_contact", mode="before")
    @classmethod
    def parse_point_of_contact(cls, v):
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                return [v]  # treat as single item list
        return v
    # Add this to TechniqueBlip, ToolBlip, PlatformBlip, LanguageFrameworkBlip

    @field_validator("references", mode="before")
    @classmethod
    def parse_references(cls, v):
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                return [v]  # treat as single URL
        return v


class PlatformDocIn(BaseModel):
    projectId: str = Field(min_length=1, max_length=100)
    projectName: str = Field(min_length=1, max_length=200)
    projectDescription: str = Field(min_length=10)          # ✅ required
    quadrantType: QuadrantType = QuadrantType.platforms
    blips: PlatformBlip
    createdBy: str = Field(min_length=1, max_length=200)    # ✅ required
    point_of_contact: Optional[List[str]] = None
    # ✅ Handle agent sending point_of_contact as a JSON string
    @field_validator("point_of_contact", mode="before")
    @classmethod
    def parse_point_of_contact(cls, v):
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                return [v]  # treat as single item list
        return v
    # Add this to TechniqueBlip, ToolBlip, PlatformBlip, LanguageFrameworkBlip
    @field_validator("references", mode="before")
    @classmethod
    def parse_references(cls, v):
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                return [v]  # treat as single URL
        return v

class LanguageFrameworkDocIn(BaseModel):
    projectId: str = Field(min_length=1, max_length=100)
    projectName: str = Field(min_length=1, max_length=200)
    projectDescription: str = Field(min_length=10)          # ✅ required
    quadrantType: QuadrantType = QuadrantType.languages_and_frameworks
    blips: LanguageFrameworkBlip
    createdBy: str = Field(min_length=1, max_length=200)    # ✅ required
    point_of_contact: Optional[List[str]] = None
    # ✅ Handle agent sending point_of_contact as a JSON string
    @field_validator("point_of_contact", mode="before")
    @classmethod
    def parse_point_of_contact(cls, v):
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                return [v]  # treat as single item list
        return v
    # Add this to TechniqueBlip, ToolBlip, PlatformBlip, LanguageFrameworkBlip

    @field_validator("references", mode="before")
    @classmethod
    def parse_references(cls, v):
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                return [v]  # treat as single URL
        return v
# ─── Output & Search ──────────────────────────────────────────────────────────

class RadarDocOut(BaseModel):
    id: str
    partitionKey: str
    quadrantType: str
    title: str
    blips: dict
    projectName: str
    projectDescription: Optional[str] = None
    createdBy: Optional[str] = None
    updatedBy: Optional[str] = None
    point_of_contact: Optional[List[str]] = None
    status: Status
    createdAt: str
    updatedAt: str


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    quadrant_type: Optional[str] = None
    top: int = Field(default=5, ge=1, le=50)

class ExtractRequest(BaseModel):
    filename: str = Field(min_length=1)  # just for logging