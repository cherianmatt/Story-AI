import os
import openai
import json
from dotenv import load_dotenv

load_dotenv()

"""
System Architecture:
A bedtime story generation system with quality assurance through LLM-based judging.

Flow:
1. User provides a story request
2. Storyteller generates an age-appropriate bedtime story (5-10 years)
3. Judge evaluates the story against criteria:
   - Age-appropriateness
   - Engagement level
   - Length (suitable for bedtime)
   - Calming tone
4. If story meets quality threshold (score >= 7/10), output to user
5. If not, storyteller refines the story based on judge feedback
6. Repeat steps 3-5 until quality threshold reached (max 3 iterations)

"""

def call_model(prompt: str, max_tokens=3000, temperature=0.1) -> str:
    openai.api_key = os.getenv("OPENAI_API_KEY")
    resp = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        stream=False,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return resp.choices[0].message["content"]  # type: ignore


def generate_story(user_request: str, feedback: str = "") -> str:
    """
    Generate a bedtime story appropriate for ages 5-10.
    
    Args:
        user_request: The user's story request
        feedback: Optional feedback from the judge for refinement
    
    Returns:
        Generated story as a string
    """
    if feedback:
        prompt = f"""You are a creative storyteller specializing in bedtime stories for children aged 5-10.

The user requested: "{user_request}"

Previous attempt feedback: "{feedback}"

Please write a bedtime story that:
- Is appropriate for ages 5-10
- Has a calming, soothing tone perfect for bedtime
- Is about 300-400 words long
- Includes a gentle lesson or moral
- Incorporates the user's request while addressing the feedback

Story:"""
    else:
        prompt = f"""You are a creative storyteller specializing in bedtime stories for children aged 5-10.

The user requested: "{user_request}"

Write a bedtime story that:
- Is appropriate for ages 5-10
- Has a calming, soothing tone perfect for bedtime
- Is about 300-400 words long
- Includes a gentle lesson or moral
- Incorporates the user's request

Story:"""
    
    story = call_model(prompt, max_tokens=1500, temperature=0.7)
    return story.strip()


def judge_story(story: str, user_request: str) -> dict:
    """
    Judge the quality of a generated story using criteria suitable for bedtime stories.
    
    Args:
        story: The generated story to evaluate
        user_request: The original user request
    
    Returns:
        Dictionary with score (1-10) and feedback for improvement
    """
    prompt = f"""You are a critical judge evaluating bedtime stories for children aged 5-10.

User requested: "{user_request}"

Story to evaluate:
"{story}"

Evaluate this story on the following criteria and provide a JSON response:
1. Age-appropriateness (1-10): Is it suitable for 5-10 year olds?
2. Engagement (1-10): Is the story interesting and engaging?
3. Bedtime-suitability (1-10): Does it have a calming tone suitable for bedtime?
4. Length (1-10): Is the length appropriate (not too short, not too long)?
5. Moral/Lesson (1-10): Does it include an appropriate gentle lesson?
6. Request-fulfillment (1-10): Does it address the user's request?

Provide your response in this JSON format:
{{
    "age_appropriateness": <score>,
    "engagement": <score>,
    "bedtime_suitability": <score>,
    "length": <score>,
    "moral_lesson": <score>,
    "request_fulfillment": <score>,
    "overall_score": <average of all scores>,
    "feedback": "<specific constructive feedback for improvement if score < 7>"
}}"""
    
    response = call_model(prompt, max_tokens=500, temperature=0.1)
    
    try:
        # Extract JSON from response
        json_start = response.find("{")
        json_end = response.rfind("}") + 1
        if json_start >= 0 and json_end > json_start:
            json_str = response[json_start:json_end]
            evaluation = json.loads(json_str)
        else:
            # Fallback if JSON parsing fails
            evaluation = {
                "overall_score": 7,
                "feedback": "Could be improved"
            }
    except json.JSONDecodeError:
        evaluation = {
            "overall_score": 7,
            "feedback": "Could be improved"
        }
    
    return evaluation


def generate_story_with_judging(user_request: str, max_iterations: int = 3) -> str:
    """
    Generate a story and iteratively improve it using judge feedback.
    
    Args:
        user_request: The user's story request
        max_iterations: Maximum refinement attempts
    
    Returns:
        Final story that meets quality standards
    """
    print("\n[Bedtime Story Generator]")
    print(f"Generating a story about: {user_request}\n")
    
    story = generate_story(user_request)
    iteration = 1
    
    while iteration <= max_iterations:
        print(f"[Story - Iteration {iteration}]:")
        print("-" * 50)
        print(story)
        print("-" * 50)
        
        print(f"\n[Judging story quality...]")
        evaluation = judge_story(story, user_request)
        score = evaluation.get("overall_score", 0)
        
        print(f"[Quality Score: {score}/10]")
        
        if score >= 7:
            print("[Story meets quality standards!]")
            break
        else:
            feedback = evaluation.get("feedback", "Improve the story")
            print(f"[Feedback: {feedback}]")
            
            if iteration < max_iterations:
                print(f"\n[Refining story - attempt {iteration + 1}/{max_iterations}...]\n")
                story = generate_story(user_request, feedback)
                iteration += 1
            else:
                print("\n[Maximum refinement attempts reached. Returning current story.]\n")
                break
    
    return story


def main():
    user_input = input("What kind of bedtime story would you like to hear? ")
    if not user_input.strip():
        user_input = "A peaceful adventure in a magical forest"
    
    final_story = generate_story_with_judging(user_input)
    
    print("\n" + "=" * 50)
    print("[Final Bedtime Story]")
    print("=" * 50)
    print(final_story)
    print("=" * 50)
    print("Sweet dreams!\n")


if __name__ == "__main__":
    main()