import os
import subprocess
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

# 1. Load environment variables from .env file
load_dotenv()

# 2. Setup API Key (Now read from environment variable)
os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

def load_kb_context(kb_path="kb.pl"):
    """
    Simple RAG step: Reads the schema/rules from the Knowledge Base so the LLM knows what predicates are available.
    """
    try:
        with open(kb_path, "r") as f:
            lines = f.readlines()
        structural_context = [line.strip() for line in lines if line.strip() and not line.startswith("rating") and not line.startswith("appears_in")]
        return "\n".join(structural_context)
    except FileNotFoundError:
        return "Knowledge base file not found."

def run_prolog_query(prolog_query, kb_path="kb.pl"):
    """
    Symbolic Reasoner: Executes the generated Prolog query.
    """
    command = [
        "swipl", "-q", "-s", kb_path, 
        "-g", f"{prolog_query}, halt."
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    return result.stdout.strip()

def logic_lm_langchain(question):
    # Fetch background context from your KB (RAG Context)
    kb_schema = load_kb_context("kb.pl")

    # 2. Define the Problem Formulator Prompt (Instruction for Logic-LM)
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are the 'Problem Formulator' inside a Logic-LM framework. 
Your job is to translate a natural language question into a single executable Prolog query.

Here is the structure/rules of the Knowledge Base you are querying:
{kb_schema}

Guidelines:
- Return ONLY the exact Prolog query string, ending with ', writeln(X)'.
- Do not include markdown formatting, backticks, or explanations.
- Use variable 'X' to represent the target answer.
- Example: If asked "Who is the top hero?", output: top_hero(X), writeln(X)"""),
        ("user", "{question}")
    ])

    # 3. Initialize LLM and Chain
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    
    # Constructing the LangChain Expression Language (LCEL) chain
    formulator_chain = prompt | llm | StrOutputParser()

    print(f"\n--- Processing Question: '{question}' ---")
    
    # 4. Generate the query via LLM
    generated_query = formulator_chain.invoke({
        "question": question,
        "kb_schema": kb_schema
    })
    
    # Clean up any potential markdown backticks the LLM might have hallucinated
    generated_query = generated_query.replace("`", "").strip()
    print(f"[LLM Formulator Generated Query]: {generated_query}")

    # 5. Run it through the Symbolic Reasoner
    raw_result = run_prolog_query(generated_query)
    
    # 6. Result Interpretation
    answer = raw_result if raw_result else "None found"
    return f"Result: {answer}"

# Execution block to test your code
if __name__ == "__main__":
    # Test Question 1 (Should output: iron_man)
    q1 = "Which superhero appears in both Avengers Assemble and the Multiverse Crisis?"
    print(logic_lm_langchain(q1))
    
    # Test Question 2 (Should output: wonder_woman)
    q2 = "Who has achieved the highest average rating across their appearances?"
    print(logic_lm_langchain(q2))
    
    # Test Question 3 (Should generate a custom query finding heroes in conflict movies)
    q3 = "Which characters are involved in the crisis or civil war conflict storylines?"
    print(logic_lm_langchain(q3))