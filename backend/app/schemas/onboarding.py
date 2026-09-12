"""Onboarding schemas"""
from pydantic import BaseModel
from typing import List
from enum import Enum


class ProficiencyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    NATIVE = "native"


class LearningGoal(str, Enum):
    TRAVEL = "travel"
    BUSINESS = "business"
    ACADEMIC = "academic"
    CULTURAL = "cultural"
    TEST_PREP = "test_prep"
    PERSONAL = "personal"


class OnboardingCompleteRequest(BaseModel):
    language: str
    proficiency_level: ProficiencyLevel
    learning_goals: List[LearningGoal]
