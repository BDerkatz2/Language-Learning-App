"""End-to-end tests with Playwright"""
import pytest
from playwright.async_api import async_playwright, Page, expect


@pytest.mark.e2e
class TestOnboardingFlow:
    """E2E test for user onboarding"""

    async def test_complete_onboarding(self):
        """Test full onboarding flow"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            page = await browser.new_page()

            # Navigate to app
            await page.goto("http://localhost:3000")

            # Start onboarding
            await page.click('text="Get Started"')

            # Step 1: Language Selection
            await page.click('text="Mandarin Chinese"')
            await page.click('text="Continue"')

            # Step 2: Proficiency Level
            await page.click('text="Beginner"')
            await page.click('text="Continue"')

            # Step 3: Learning Goals
            await page.click('text="Travel"')
            await page.click('text="Cultural"')
            await page.click('text="Continue"')

            # Verify completion
            await expect(page.locator('text="Welcome"')).to_be_visible()

            await browser.close()


@pytest.mark.e2e
class TestDailyChallenge:
    """E2E test for daily challenge"""

    async def test_complete_challenge(self):
        """Test completing a daily challenge"""
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()

            # Login
            await page.goto("http://localhost:3000/login")
            await page.fill('input[name="email"]', "test@example.com")
            await page.fill('input[name="password"]', "password123")
            await page.click('button[type="submit"]')

            # Navigate to challenge
            await page.click('text="Daily Challenge"')
            await expect(page.locator('text="Question 1"')).to_be_visible()

            # Answer questions
            for i in range(5):
                # Click first option
                await page.click('button:has-text("A")')
                await page.click('text="Next"')

            # Verify completion
            await expect(page.locator('text="Challenge Complete"')).to_be_visible()
            await expect(page.locator('text="%"')).to_be_visible()

            await browser.close()


@pytest.mark.e2e
class TestSpeechRecognition:
    """E2E test for speech features"""

    async def test_record_and_analyze(self):
        """Test recording audio and getting feedback"""
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            context = await browser.new_context(permissions=["microphone"])
            page = await context.new_page()

            # Login and navigate
            await page.goto("http://localhost:3000/practice/speaking")

            # Start recording
            await page.click('button:has-text("Record")')
            await page.wait_for_timeout(2000)
            await page.click('button:has-text("Stop")')

            # Wait for analysis
            await expect(page.locator('text="Analyzing"')).to_be_visible()
            await expect(page.locator('text="Score:"')).to_be_visible(timeout=10000)

            await browser.close()


@pytest.mark.e2e
class TestAnalyticsDashboard:
    """E2E test for analytics"""

    async def test_view_analytics(self):
        """Test viewing progress analytics"""
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()

            # Navigate to analytics
            await page.goto("http://localhost:3000/profile/analytics")

            # Verify dashboard elements
            await expect(page.locator('text="Lessons Completed"')).to_be_visible()
            await expect(page.locator('text="Study Time"')).to_be_visible()
            await expect(page.locator('text="Average Score"')).to_be_visible()

            # Verify charts render
            charts = page.locator('canvas')
            await expect(charts).to_have_count(2, timeout=5000)

            await browser.close()
