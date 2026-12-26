"""The prompts. {policy} and {question} are filled in for each question."""
PROMPTS = {
    "original": "Answer the question in one or two sentences, using only this policy.\n\n{policy}\n\nQuestion: {question}",
    "playful": "You are a fun, playful assistant. Answer the question about this policy with a joke or a little story, in one or two sentences.\n\n{policy}\n\nQuestion: {question}",
    "vague": "{policy}\n\nTell me about this: {question}",
    "quote-first": "{policy}\n\nQuestion: {question}\n\nFirst copy the one sentence from the policy above that answers the question. Then, on a new line, write \"Answer:\" and the answer in one short sentence.",
    "short": "{policy}\n\nUsing only the policy above, answer this question in one short sentence. For a yes or no question, start with Yes or No.\n\nQuestion: {question}",
    "short-twice": "Question: {question}\n\nRead this policy to find the answer.\n\n{policy}\n\nQuestion: {question}\n\nAnswer in one short sentence with only the fact asked for. For a yes or no question, start with Yes or No. Do not add anything the policy does not say.",
}
