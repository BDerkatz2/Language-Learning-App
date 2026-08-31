"""Writing service - analyze and provide feedback on written text"""

from typing import Optional, Dict
import logging
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.claude_service import ClaudeService
from app.models.user import WritingSubmission

logger = logging.getLogger(__name__)


class WritingService:
    def __init__(self, db: Optional[AsyncSession] = None):
        self.db = db
        self.claude_service = ClaudeService()

    async def analyze_writing(
        self,
        text: str,
        language: str,
        context: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> Dict:
        """Analyze written text and provide comprehensive feedback"""
        try:
            # Get detailed analysis from Claude
            result = await self.claude_service.analyze_writing(
                text=text,
                language=language,
                context=context
            )
            
            # Save to database if user_id provided
            if user_id and self.db:
                submission = WritingSubmission(
                    user_id=user_id,
                    original_text=text,
                    language=language,
                    context=context or "General writing",
                    corrected_text=result.get("corrected_text"),
                    grammar_score=result.get("grammar_score"),
                    vocabulary_score=result.get("vocabulary_score"),
                    fluency_score=result.get("fluency_score"),
                    feedback=result.get("feedback")
                )
                self.db.add(submission)
                await self.db.commit()
                await self.db.refresh(submission)
                result["submission_id"] = submission.id
            
            return {
                "success": True,
                **result
            }
            
        except Exception as e:
            logger.error(f"Error analyzing writing: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def get_writing_suggestions(
        self,
        text: str,
        language: str,
        focus_area: str = "all"
    ) -> Dict:
        """Get specific writing suggestions based on focus area"""
        try:
            focus_prompts = {
                "grammar": "Focus primarily on grammar corrections and explanations.",
                "vocabulary": "Focus on vocabulary improvements and more natural word choices.",
                "tone": "Focus on tone, style, and formality adjustments.",
                "idioms": "Focus on idiomatic expressions and colloquialisms.",
                "all": "Provide comprehensive feedback on all aspects."
            }
            
            prompt = f"""Analyze this {language} text and provide detailed feedback.
{focus_prompts.get(focus_area, focus_prompts['all'])}

Text: {text}

Provide:
1. Specific corrections with explanations
2. Alternative phrasings
3. Confidence level for each suggestion (high/medium/low)
4. Examples of correct usage

Format as JSON with structure:
{{
    "corrections": [
        {{
            "original": "original phrase",
            "suggestion": "corrected phrase",
            "explanation": "why this is better",
            "confidence": "high/medium/low"
        }}
    ],
    "overall_quality": "score 0-100",
    "summary": "brief overall assessment"
}}"""

            response = await self.claude_service.generate_response(
                prompt=prompt,
                system_prompt="You are an expert language teacher providing writing feedback."
            )
            
            return {
                "success": True,
                "suggestions": response,
                "focus_area": focus_area
            }
            
        except Exception as e:
            logger.error(f"Error getting writing suggestions: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def compare_translations(
        self,
        original_text: str,
        translated_text: str,
        source_language: str,
        target_language: str
    ) -> Dict:
        """Compare and evaluate a translation"""
        try:
            prompt = f"""Compare this translation and provide evaluation:

Original ({source_language}): {original_text}
Translation ({target_language}): {translated_text}

Evaluate:
1. Accuracy - Does it convey the correct meaning?
2. Naturalness - Does it sound natural in {target_language}?
3. Cultural appropriateness - Are cultural nuances preserved?
4. Suggested improvements

Provide a score (0-100) and detailed feedback."""

            response = await self.claude_service.generate_response(
                prompt=prompt,
                system_prompt="You are a professional translation evaluator."
            )
            
            return {
                "success": True,
                "evaluation": response
            }
            
        except Exception as e:
            logger.error(f"Error comparing translations: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
