import os
import subprocess
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

# 1. Initialize environment and model
load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", api_key=os.getenv("GEMINI_API_KEY"), temperature=0)

def load_kb_context(question, kb_path="kb.pl"):
    """RAG Step: Extracts relevant facts and rules from kb.pl."""
    try:
        with open(kb_path, "r") as f:
            lines = [line.strip() for line in f if line.strip()]
        rules = [l for l in lines if l.startswith("character") or ":-" in l or l.startswith("%")]
        keywords = ["iron_man", "batman", "wonder_woman", "captain_america", "black_widow", 
                    "assemble", "crisis", "civil", "league", "collide"]
        relevant_facts = [l for l in lines if any(kw in l.lower() for kw in keywords if kw in question.lower())]
        return "\n".join(rules + ["\n% --- Retrieved Facts ---"] + list(set(relevant_facts)))
    except FileNotFoundError:
        return "Knowledge base file not found."

def run_prolog_with_trace(prolog_query, kb_path="kb.pl"):
    """Symbolic Reasoner: Evaluates standard Prolog true/false outcome."""
    command = [
        "swipl", "-q", "-s", kb_path, 
        "-g", f"({prolog_query} -> writeln('true') ; writeln('false')), halt."
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    return result.stdout.strip()

def logic_lm_with_trace(question):
    kb_schema = load_kb_context(question, "kb.pl")

    # 2. Formulate query
    formulator_prompt = ChatPromptTemplate.from_messages([
        ("system", """Translate the question into a single raw Prolog predicate query.
            Knowledge Base structure:
            {kb_schema}
            Return ONLY the predicate name and terms. No markdown, no variables like X.
            Example: "Is Wonder Woman the top hero?" -> top_hero(wonder_woman)"""),
            ("user", "{question}")
    ])
    generated_query = (formulator_prompt | llm | StrOutputParser()).invoke({
        "question": question, "kb_schema": kb_schema
    }).replace("`", "").strip()

    # 3. Evaluate truth value
    boolean_result = run_prolog_with_trace(generated_query)

    # 4. Generate streamlined inference trace
    trace_prompt = ChatPromptTemplate.from_messages([
        ("system", """Output a highly concise Query, True/False Result, and a short numbered Logical Inference Trace (max 3 points) demonstrating fact deduction.
        Format:
        Query: [query]
        Result: [result]

        Logical Inference Trace:
        1. [retrieved facts]
        2. [deduction]
        3. [rule verification]
        Conclusion: [Verified True / Proven False]"""),
                ("user", """Question: {question}\nQuery: {query}\nResult: {result}\nKB Context:\n{kb_schema}""")
            ])
    
    return (trace_prompt | llm | StrOutputParser()).invoke({
        "question": question, "query": generated_query, "result": boolean_result, "kb_schema": kb_schema
    })

if __name__ == "__main__":
    print(logic_lm_with_trace("Is Wonder Woman the top hero based on ratings?"))
    print("\n" + "-"*50 + "\n")
    print(logic_lm_with_trace("Does Captain America appear in the movie Multiverse Crisis?"))