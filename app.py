import ast
import operator as op
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()

# --- Safe math evaluator ---
operators = {
    ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
    ast.Div: op.truediv, ast.Pow: op.pow, ast.BitXor: op.xor,
    ast.USub: op.neg
}

def eval_expr(expr):
    try:
        def eval_(node):
            if isinstance(node, ast.Constant):  # Python 3.8+
                return node.n
            elif isinstance(node, ast.Num):  # Older Python
                return node.n
            elif isinstance(node, ast.BinOp):
                return operators[type(node.op)](eval_(node.left), eval_(node.right))
            elif isinstance(node, ast.UnaryOp):
                return operators[type(node.op)](eval_(node.operand))
            else:
                raise TypeError(node)
        return str(eval_(ast.parse(expr, mode='eval').body))
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"

# --- Request model ---
class MathRequest(BaseModel):
    problem: str

# --- API endpoint (offline) ---
@app.post("/solve")
def solve_problem(request: MathRequest):
    result = eval_expr(request.problem)
    return {
        "explanation": f"Step 1: Compute {request.problem}\nFinal Answer: {result}"
    }

# --- Serve frontend ---
@app.get("/")
def serve_frontend():
    with open("index.html", "r") as f:
        return HTMLResponse(content=f.read())