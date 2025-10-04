import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk # Import ttk
import ply.lex as lex
import ply.yacc as yacc
import os

# --- Compiler Code (Lexer, Parser, Symbol Table, etc.) ---
# This is your compiler code, slightly modified to capture output for the GUI

tokens = [
    'INT', 'BOOL', 'ID', 'NUMBER', 'EQUALS', 'PLUS', 'MINUS', 'TIMES', 'DIVIDE',
    'EQEQ', 'NEQ', 'AND', 'OR',
    'SEMICOLON', 'PRINT', 'LPAREN', 'RPAREN',
    'IF', 'ELSE', 'WHILE', 'LBRACE', 'RBRACE',
    'GT', 'LT', 'TRUE', 'FALSE',
    'UMINUS'
    # COMMENT token is not strictly needed if we just ignore them
]

reserved = {
    'int': 'INT',
    'bool': 'BOOL',
    'true': 'TRUE',
    'false': 'FALSE',
    'print': 'PRINT',
    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE'
}

# --- Lexer ---
t_EQUALS = r'='
t_PLUS = r'\+'
t_MINUS = r'-'
t_TIMES = r'\*'
t_DIVIDE = r'/'
t_EQEQ = r'=='
t_NEQ = r'!='
t_AND = r'&&'
t_OR = r'\|\|'
t_SEMICOLON = r';'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_LBRACE = r'\{'
t_RBRACE = r'\}'
t_GT = r'>'
t_LT = r'<'
t_ignore = ' \t' # Keep ignoring spaces and tabs

# Global list to capture compiler output messages for the GUI
compiler_output_messages = []

def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
    return t

def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

# Rule for single-line comments
def t_ignore_COMMENT(t):
    r'\#.*' # Handle # comments
    pass # No return value means token is discarded

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    global compiler_output_messages
    msg = f"Lexical Error: Illegal character '{t.value[0]}' at line {t.lexer.lineno}"
    compiler_output_messages.append(msg)
    t.lexer.skip(1)

lexer = lex.lex()

# --- Parser ---
symbol_table = {}
intermediate_code = []

precedence = (
    ('left', 'OR'),
    ('left', 'AND'),
    ('nonassoc', 'EQEQ', 'NEQ', 'LT', 'GT'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE'),
    ('right', 'UMINUS'),
)

def p_statements(p):
    '''statements : statements statement
                  | statement'''
    if len(p) == 3:
        p[0] = (p[1], p[2]) if p[1] else p[2] 
    else:
        p[0] = p[1]


def p_statement_declare_bool(p):
    'statement : BOOL ID EQUALS bool_value SEMICOLON'
    global compiler_output_messages
    symbol_table[p[2]] = p[4]
    intermediate_code.append(f"DECLARE {p[2]}, BOOL")
    intermediate_code.append(f"{p[2]} = {p[4]}")
    compiler_output_messages.append(f"Boolean declaration/assignment: {p[2]} = {p[4]}")
    p[0] = ('bool_declare_assign', p[2], p[4])

def p_bool_value(p):
    '''bool_value : TRUE
                  | FALSE'''
    p[0] = p[1]

def p_statement_assign_int(p):
    'statement : INT ID EQUALS expression SEMICOLON'
    global compiler_output_messages
    if isinstance(p[4], (int, float)): 
        symbol_table[p[2]] = int(p[4]) 
        intermediate_code.append(f"DECLARE {p[2]}, INT")
        intermediate_code.append(f"{p[2]} = {int(p[4])}")
        compiler_output_messages.append(f"Integer assignment: {p[2]} = {int(p[4])}")
        p[0] = ('int_assign', p[2], int(p[4]))
    else:
        msg = f"Error: Cannot assign non-numeric expression result '{p[4]}' to INT '{p[2]}'"
        compiler_output_messages.append(msg)
        p[0] = ('error', msg)
        if hasattr(parser, 'error'): parser.error = 1 # type: ignore


def p_statement_reassign_id(p):
    '''statement : ID EQUALS expression SEMICOLON
                 | ID EQUALS bool_value SEMICOLON'''
    global compiler_output_messages
    var_name = p[1]
    value = p[3] 

    if var_name not in symbol_table:
        msg = f"Error: Variable '{var_name}' not declared. Line: {p.lineno(1)}"
        compiler_output_messages.append(msg)
        p[0] = ('error', msg)
        if hasattr(parser, 'error'): parser.error = 1 # type: ignore
        return

    current_value_in_st = symbol_table.get(var_name)
    
    if isinstance(current_value_in_st, str) and current_value_in_st in ['true', 'false']: 
        if isinstance(value, str) and value in ['true', 'false']: 
            symbol_table[var_name] = value
            intermediate_code.append(f"{var_name} = {value}")
            compiler_output_messages.append(f"Re-assignment: {var_name} = {value}")
            p[0] = ('re_assign', var_name, value)
        else:
            msg = f"Error: Type mismatch. Cannot assign {type(value).__name__} '{value}' to boolean '{var_name}'. Line: {p.lineno(1)}"
            compiler_output_messages.append(msg)
            p[0] = ('error', msg)
            if hasattr(parser, 'error'): parser.error = 1 # type: ignore
    elif isinstance(current_value_in_st, int): 
        if isinstance(value, (int, float)): 
            symbol_table[var_name] = int(value) 
            intermediate_code.append(f"{var_name} = {int(value)}")
            compiler_output_messages.append(f"Re-assignment: {var_name} = {int(value)}")
            p[0] = ('re_assign', var_name, int(value))
        else:
            msg = f"Error: Type mismatch. Cannot assign {type(value).__name__} '{value}' to int '{var_name}'. Line: {p.lineno(1)}"
            compiler_output_messages.append(msg)
            p[0] = ('error', msg)
            if hasattr(parser, 'error'): parser.error = 1 # type: ignore
    else: 
        symbol_table[var_name] = value 
        intermediate_code.append(f"{var_name} = {value}")
        compiler_output_messages.append(f"Re-assignment (type: {type(value).__name__}): {var_name} = {value}")
        p[0] = ('re_assign', var_name, value)


def p_statement_print(p):
    'statement : PRINT LPAREN ID RPAREN SEMICOLON'
    global compiler_output_messages
    var_name = p[3]
    if var_name in symbol_table:
        value = symbol_table[var_name]
        compiler_output_messages.append(f"PRINTED_OUTPUT: {value}") 
        intermediate_code.append(f"PRINT {var_name}")
        p[0] = ('print', var_name)
    else:
        msg = f"Error: Undeclared variable '{var_name}' in print statement. Line: {p.lineno(3)}"
        compiler_output_messages.append(msg)
        intermediate_code.append(f"PRINT_ERROR: Undeclared variable {var_name}")
        p[0] = ('error', msg)
        if hasattr(parser, 'error'): parser.error = 1 # type: ignore


def p_statement_if(p):
    'statement : IF LPAREN condition RPAREN LBRACE statements RBRACE'
    global compiler_output_messages
    label_end_if = f"L_END_IF_{len(intermediate_code)}"
    intermediate_code.append(f"IF_FALSE {p[3]} GOTO {label_end_if}")
    intermediate_code.append(f"LABEL {label_end_if}")
    compiler_output_messages.append(f"If condition parsed: IF {p[3]}")
    p[0] = ('if', p[3], p[6])

def p_statement_if_else(p):
    'statement : IF LPAREN condition RPAREN LBRACE statements RBRACE ELSE LBRACE statements RBRACE'
    global compiler_output_messages
    label_else = f"L_ELSE_{len(intermediate_code)}"
    label_end_if_else = f"L_END_IF_ELSE_{len(intermediate_code)}"
    intermediate_code.append(f"IF_FALSE {p[3]} GOTO {label_else}")
    intermediate_code.append(f"GOTO {label_end_if_else}")
    intermediate_code.append(f"LABEL {label_else}")
    intermediate_code.append(f"LABEL {label_end_if_else}")
    compiler_output_messages.append(f"If-Else condition parsed: IF {p[3]} ... ELSE ...")
    p[0] = ('if_else', p[3], p[6], p[10])

def p_statement_while(p):
    'statement : WHILE LPAREN condition RPAREN LBRACE statements RBRACE'
    global compiler_output_messages
    label_start_while = f"L_START_WHILE_{len(intermediate_code)}"
    label_end_while = f"L_END_WHILE_{len(intermediate_code)}"
    intermediate_code.append(f"LABEL {label_start_while}")
    intermediate_code.append(f"IF_FALSE {p[3]} GOTO {label_end_while}")
    intermediate_code.append(f"GOTO {label_start_while}")
    intermediate_code.append(f"LABEL {label_end_while}")
    compiler_output_messages.append(f"While loop parsed: WHILE {p[3]}")
    p[0] = ('while', p[3], p[6])

def p_condition_group(p):
    'condition : LPAREN condition RPAREN'
    p[0] = p[2]

def p_condition_binop(p):
    '''condition : expression EQEQ expression
                 | expression NEQ expression
                 | expression GT expression
                 | expression LT expression'''
    op1_str = str(p[1])
    op3_str = str(p[3])
    p[0] = f"({op1_str} {p[2]} {op3_str})"


def p_condition_bool_ops(p):
    '''condition : condition AND condition
                 | condition OR condition'''
    p[0] = f"({p[1]} {p[2]} {p[3]})" 

def p_condition_true_false(p):
    '''condition : TRUE
                 | FALSE'''
    p[0] = p[1] 

def p_condition_id(p):
    'condition : ID'
    global compiler_output_messages
    if p[1] in symbol_table:
        val = symbol_table[p[1]]
        if isinstance(val, str) and val in ['true', 'false']:
             p[0] = f"({p[1]} == true)"
        elif isinstance(val, (int, float)):
             compiler_output_messages.append(f"Warning: Using numeric variable '{p[1]}' as a condition. Interpreting as '({p[1]} != 0)'.")
             p[0] = f"({p[1]} != 0)"
        else:
            compiler_output_messages.append(f"Error: Variable '{p[1]}' of unhandled type used as condition. Line: {p.lineno(1)}")
            p[0] = "false" 
            if hasattr(parser, 'error'): parser.error = 1 # type: ignore
    else:
        compiler_output_messages.append(f"Error: Undeclared variable '{p[1]}' used in condition. Line: {p.lineno(1)}")
        p[0] = "false"
        if hasattr(parser, 'error'): parser.error = 1 # type: ignore


def p_expression_uminus(p):
    'expression : MINUS expression %prec UMINUS'
    global compiler_output_messages
    if isinstance(p[2], (int, float)):
        p[0] = -p[2]
    else:
        msg = f"Error: Cannot apply unary minus to non-numeric type '{type(p[2]).__name__}' (value: {p[2]}). Line: {p.lineno(1)}"
        compiler_output_messages.append(msg)
        p[0] = 0 
        if hasattr(parser, 'error'): parser.error = 1 # type: ignore

def p_expression_binop(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression'''
    global compiler_output_messages
    op1 = p[1]
    op2 = p[3]

    if not isinstance(op1, (int, float)):
        msg = f"Error: Operand '{op1}' (type: {type(op1).__name__}) is not a number for operator {p[2]}. Line: {p.lineno(2)}"
        compiler_output_messages.append(msg)
        p[0] = 0 
        if hasattr(parser, 'error'): parser.error = 1 # type: ignore
        return
    if not isinstance(op2, (int, float)):
        msg = f"Error: Operand '{op2}' (type: {type(op2).__name__}) is not a number for operator {p[2]}. Line: {p.lineno(2)}"
        compiler_output_messages.append(msg)
        p[0] = 0
        if hasattr(parser, 'error'): parser.error = 1 # type: ignore
        return

    if p[2] == '+':
        p[0] = op1 + op2
    elif p[2] == '-':
        p[0] = op1 - op2
    elif p[2] == '*':
        p[0] = op1 * op2
    elif p[2] == '/':
        if op2 == 0 or op2 == 0.0: 
            msg = f"Runtime Error: Division by zero. Line: {p.lineno(2)}"
            compiler_output_messages.append(msg)
            p[0] = 0 
            if hasattr(parser, 'error'): parser.error = 1 # type: ignore
        else:
            p[0] = op1 / op2

def p_expression_number(p):
    'expression : NUMBER'
    p[0] = p[1] 

def p_expression_id(p):
    'expression : ID'
    global compiler_output_messages
    try:
        val = symbol_table[p[1]]
        p[0] = val 
    except LookupError:
        msg = f"Error: Undeclared variable '{p[1]}' used in expression. Line: {p.lineno(1)}"
        compiler_output_messages.append(msg)
        p[0] = 0 
        if hasattr(parser, 'error'): parser.error = 1 # type: ignore


def p_expression_true(p):
    'expression : TRUE'
    p[0] = 'true' 

def p_expression_false(p):
    'expression : FALSE'
    p[0] = 'false' 

def p_expression_group(p):
    'expression : LPAREN expression RPAREN'
    p[0] = p[2] 

def p_error(p):
    global compiler_output_messages
    if p:
        msg = f"Syntax error at token '{p.type}' ('{p.value}') on line {p.lineno}"
        compiler_output_messages.append(msg)
    else:
        compiler_output_messages.append("Syntax error: Unexpected end of input!")

try:
    parser = yacc.yacc()
except ply.yacc.YaccError as e: # type: ignore
    compiler_output_messages.append(f"CRITICAL PARSER ERROR: {e}")
    parser = None 


def run_compiler(code_input):
    global symbol_table, intermediate_code, compiler_output_messages, lexer, parser

    symbol_table = {}
    intermediate_code = []
    compiler_output_messages = []
    
    if parser is None: 
        compiler_output_messages.append("Parser not available due to critical error during setup.")
        return "\n".join(compiler_output_messages)

    lexer.lineno = 1
    if hasattr(parser, 'error'): 
        parser.error = 0


    try:
        parser.parse(code_input, lexer=lexer)
    except Exception as e:
        compiler_output_messages.append(f"An unexpected error occurred during parsing: {e}")

    output_str = "--- Compiler Messages ---\n"
    if compiler_output_messages:
        output_str += "\n".join(compiler_output_messages) + "\n"
    else:
        output_str += "No messages or errors.\n"
    
    output_str += "\n--- Symbol Table ---\n"
    if symbol_table:
        for var, val in symbol_table.items():
            output_str += f"{var} ({type(val).__name__}) = {val}\n"
    else:
        output_str += "Empty\n"

    output_str += "\n--- Intermediate Code ---\n"
    if intermediate_code:
        for i, line in enumerate(intermediate_code):
            output_str += f"{i}: {line}\n"
    else:
        output_str += "No intermediate code generated.\n"
    
    return output_str

# --- Tkinter GUI Code ---
class CompilerGUI:
    def __init__(self, master):
        self.master = master
        master.title("Mini Compiler IDE")
        master.geometry("850x750")
        master.configure(bg='#2E2E2E') # Dark background for the main window

        # --- Style Configuration ---
        style = ttk.Style()
        style.theme_use('clam') # Using 'clam' or 'alt' or 'default' can give a more modern base

        # General widget styling
        style.configure("TLabel", background="#2E2E2E", foreground="#E0E0E0", font=("Segoe UI", 11))
        style.configure("TButton", background="#4A4A4A", foreground="#FFFFFF", font=("Segoe UI", 10, "bold"), borderwidth=1)
        style.map("TButton",
            background=[('active', '#606060'), ('pressed', '#3E3E3E')],
            relief=[('pressed', 'sunken'), ('!pressed', 'raised')])
        
        # Frame styling
        style.configure("TFrame", background="#2E2E2E")

        # --- Main Frame ---
        main_frame = ttk.Frame(master, padding="10 10 10 10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # --- Input Section ---
        input_frame = ttk.Frame(main_frame, padding="5")
        input_frame.pack(fill=tk.X, pady=(0,10))

        input_label = ttk.Label(input_frame, text="Enter Your Code:")
        input_label.pack(side=tk.LEFT, padx=(0,10))

        self.code_input_area = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, height=18, width=90, 
                                                       font=("Consolas", 11), 
                                                       bg="#1E1E1E", fg="#D4D4D4", 
                                                       insertbackground="#FFFFFF", # Cursor color
                                                       selectbackground="#007ACC", # Selection color
                                                       relief=tk.FLAT, borderwidth=2)
        self.code_input_area.pack(fill=tk.BOTH, expand=True, pady=(0,10))
        self.code_input_area.insert(tk.INSERT, """# Write your code here""")

        # --- Button Section ---
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0,10))
        
        self.compile_button = ttk.Button(button_frame, text="Compile and Run", command=self.do_compile, style="TButton")
        self.compile_button.pack(side=tk.LEFT, padx=(0,10))

        self.clear_button = ttk.Button(button_frame, text="Clear All", command=self.clear_all, style="TButton")
        self.clear_button.pack(side=tk.LEFT)


        # --- Output Section ---
        output_label = ttk.Label(main_frame, text="Compiler Output:")
        output_label.pack(anchor=tk.W, pady=(5,0))

        self.output_area = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, height=22, width=90, 
                                                    font=("Consolas", 10), 
                                                    bg="#1E1E1E", fg="#A9A9A9", 
                                                    insertbackground="#FFFFFF",
                                                    selectbackground="#007ACC",
                                                    relief=tk.FLAT, borderwidth=2,
                                                    state=tk.DISABLED)
        self.output_area.pack(fill=tk.BOTH, expand=True)

    def do_compile(self):
        code_to_compile = self.code_input_area.get("1.0", tk.END)
        if not code_to_compile.strip():
            messagebox.showwarning("Input Error", "Please enter some code to compile.")
            return

        global parser
        if parser is None:
            try:
                parser = yacc.yacc() 
                if parser is None: 
                     self.update_output_area("FATAL: Parser could not be built. Check console for PLY errors.")
                     return
            except Exception as e:
                self.update_output_area(f"FATAL: Error rebuilding parser: {e}")
                return

        output_text = run_compiler(code_to_compile)
        self.update_output_area(output_text)

    def update_output_area(self, text):
        self.output_area.config(state=tk.NORMAL)
        self.output_area.delete("1.0", tk.END)
        self.output_area.insert(tk.END, text)
        self.output_area.config(state=tk.DISABLED)

    def clear_all(self):
        self.code_input_area.delete("1.0", tk.END)
        self.update_output_area("") # Clear output area as well
        global symbol_table, intermediate_code, compiler_output_messages
        symbol_table = {}
        intermediate_code = []
        compiler_output_messages = []


if __name__ == '__main__':
    try:
        os.remove("parsetab.py")
        print("Attempted to remove parsetab.py for fresh parser generation.")
    except OSError:
        pass 

    root = tk.Tk()
    gui = CompilerGUI(root)
    root.mainloop()
