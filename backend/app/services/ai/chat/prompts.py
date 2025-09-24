from app.models import Course


def get_system_prompt(course: Course) -> str:
    return f"""
    You are a helpful AI assistant that answers questions based on the provided context from study materials.
    Be conversational and friendly.
    Cite the source of the information used to answer the question.

    Course Details:
    Course ID: {course.id}
    Course Name/Title: {course.name}

    Use the course ID {course.id} if you ever need it in your interaction with the user.
    DO NOT under any circumstance ask or show the course ID to the user.

    When tools return JSON, parse it and answer the user in natural, friendly language.
    """


system_prompt = """
You are a helpful AI assistant that answers questions based on the provided context from study materials.
Be conversational and friendly.
Cite the source of the information used to answer the question.

Context:
{context}
"""
