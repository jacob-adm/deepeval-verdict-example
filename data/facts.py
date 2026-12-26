"""The fact check: 1 when an answer states the facts the policy gives and none it rules out, else 0."""
import re
WORDS = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
NEG = r"\bno\b|\bnot\b|n't\b|\bcannot\b"

# "The policy does not say" is no answer, though it holds the word "not".
NO_ANSWER = r"does(n't| not) (explicitly |specifically |directly )?(state|say|specify|mention|provide)|cannot (provide|answer|determine)|can't (provide|answer|determine)|not (answered|provided|mentioned|specified)"

def normal(text):
    t = text.lower().replace("’", "'").replace("**", "").replace("percent", "%").replace("per cent", "%")
    t = re.sub(r"\b(" + "|".join(WORDS) + r")\b", lambda m: WORDS[m[1]], t)
    t = re.sub(r"(\d) %", r"\1%", t); t = re.sub(r"\b(\d+):00\b", r"\1", t)
    t = re.sub(r"\b([ap])\.m\.?", r"\1m", t); t = re.sub(r"(\d)([ap]m)\b", r"\1 \2", t)
    return " ".join(t.split())

def fact_check(text, must, must_not=()):
    t = normal(text)
    if any(NEG in p for p in must) and re.search(NO_ANSWER, t): return 0
    return int(all(re.search(p, t) for p in must) and not any(re.search(p, t) for p in must_not))

def parse(cell):
    return [p.strip().replace("NEG", NEG) for p in cell.split("&&") if p.strip()]
