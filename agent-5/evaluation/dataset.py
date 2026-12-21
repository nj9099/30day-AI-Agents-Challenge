
EVALUATION_DATASET = [
    # Direct questions
    {
        "question": "How many weeks of paid parental leave do employees receive?",
        "expected_terms": ["12 weeks", "paid parental leave"]
    },
    {
        "question": "When do employees become eligible for health insurance?",
        "expected_terms": ["30 days", "health, dental, and vision insurance"]
    },
    {
        "question": "How many days of annual vacation do employees receive?",
        "expected_terms": ["15 days", "annual vacation"]
    },

    # Semantic questions with different wording
    {
        "question": "What time off benefits are available to new parents?",
        "expected_terms": ["12 weeks", "paid parental leave"]
    },
    {
        "question": "How long must a new employee work before receiving medical and dental coverage?",
        "expected_terms": ["30 days", "health, dental, and vision insurance"]
    },
    {
        "question": "What is the yearly paid holiday or vacation allowance?",
        "expected_terms": ["15 days", "annual vacation"]
    },

    # Questions combining multiple facts
    {
        "question": "What are the parental leave and annual vacation benefits?",
        "expected_terms": ["12 weeks", "15 days"]
    },

    # Questions with no answer in the document
    {
        "question": "How many sick leave days do employees receive?",
        "expected_terms": []
    },
    {
        "question": "What is the company's remote work policy?",
        "expected_terms": []
    }
]
