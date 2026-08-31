import anthropic
from typing import Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class ClaudeService:
    """Service for interacting with Anthropic Claude API"""
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = "claude-3-5-sonnet-20241022"
    
    async def generate_learning_plan(
        self,
        user_level: str,
        target_language: str,
        native_language: str,
        learning_goals: list[str],
        available_time: int,  # minutes per day
        interests: list[str] = None
    ) -> dict:
        """
        Generate personalized learning plan using Claude
        """
        prompt = f"""Create a personalized language learning plan for a student with the following profile:

Target Language: {target_language}
Native Language: {native_language}
Current Level: {user_level}
Learning Goals: {', '.join(learning_goals)}
Available Time: {available_time} minutes per day
Interests: {', '.join(interests) if interests else 'General'}

Please create a comprehensive learning plan that includes:
1. Weekly milestones and objectives
2. Daily lesson structure with time breakdowns
3. Recommended focus areas (vocabulary, grammar, speaking, listening, writing, reading)
4. Specific topics to cover each week
5. Suggested practice activities
6. Progress checkpoints

Focus on practical, conversational language rather than overly formal or academic language.
Include colloquial expressions and common speech patterns used in everyday conversations.

Return the plan as a structured JSON object."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Parse Claude's response
            plan_text = message.content[0].text
            
            return {
                "plan": plan_text,
                "model": self.model,
                "generated_at": message.id
            }
            
        except Exception as e:
            logger.error(f"Error generating learning plan: {str(e)}")
            raise
    
    async def analyze_writing(
        self,
        text: str,
        language: str,
        context: Optional[str] = None
    ) -> dict:
        """
        Analyze written text and provide corrections and suggestions
        """
        prompt = f"""Analyze the following text written in {language}:

Text: {text}
Context: {context if context else 'General writing'}

Please provide:
1. Grammar corrections with explanations
2. Vocabulary suggestions (more natural/common alternatives)
3. Tone and style feedback (formal vs informal, natural vs awkward)
4. Cultural or idiomatic improvements
5. Overall fluency score (0-100)

Focus on making the language sound more natural and conversational, as a native speaker would use.
Highlight both errors and opportunities for more natural expression.

Return as structured JSON."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            feedback = message.content[0].text
            
            return {
                "feedback": feedback,
                "model": self.model
            }
            
        except Exception as e:
            logger.error(f"Error analyzing writing: {str(e)}")
            raise
    
    async def generate_conversation_practice(
        self,
        language: str,
        level: str,
        topic: str,
        focus_on_colloquial: bool = True
    ) -> dict:
        """
        Generate conversation practice scenarios
        """
        colloquial_note = "Use colloquial, everyday language that native speakers actually use in casual conversations." if focus_on_colloquial else ""
        
        prompt = f"""Generate a conversation practice scenario in {language} for a {level} level learner.

Topic: {topic}
{colloquial_note}

Provide:
1. A realistic dialogue (6-10 exchanges)
2. Key vocabulary with translations
3. Common expressions used
4. Cultural notes about the conversation context
5. Practice questions for the learner

Make the dialogue natural and realistic, not textbook-style."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            scenario = message.content[0].text
            
            return {
                "scenario": scenario,
                "model": self.model
            }
            
        except Exception as e:
            logger.error(f"Error generating conversation practice: {str(e)}")
            raise
    
    async def generate_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 2048
    ) -> str:
        """
        Generate a response from Claude for any prompt
        """
        try:
            messages = [{"role": "user", "content": prompt}]
            
            kwargs = {
                "model": self.model,
                "max_tokens": max_tokens,
                "messages": messages
            }
            
            if system_prompt:
                kwargs["system"] = system_prompt
            
            message = self.client.messages.create(**kwargs)
            
            return message.content[0].text
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise
