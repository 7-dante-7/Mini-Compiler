# Mini Compiler IDE

A complete compiler implementation for a simple programming language with a modern GUI interface.

## Features

### 🚀 **Compiler Features**
- **Lexical Analysis**: Token-based parsing with error reporting
- **Syntax Analysis**: Grammar-based parsing with precedence rules
- **Symbol Table**: Variable tracking and type management
- **Intermediate Code Generation**: Three-address code output
- **Error Handling**: Comprehensive error reporting with line numbers

### 🎨 **IDE Features**
- **Modern GUI**: Dark-themed interface with professional styling
- **Code Editor**: Full-featured text editor with syntax highlighting
- **Output Display**: Formatted compiler output with symbol table and intermediate code
- **File Operations**: Save, load, and manage source files

### 📝 **Language Support**
- **Data Types**: `int`, `bool`
- **Variables**: Declaration, assignment, and reassignment
- **Operators**: Arithmetic (`+`, `-`, `*`, `/`), Comparison (`==`, `!=`, `>`, `<`), Logical (`&&`, `||`)
- **Control Structures**: `if-else`, `while` loops
- **I/O**: `print()` statements
- **Comments**: Single-line comments with `#`

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Setup
1. **Download the project files**
   - `minigui.py` - Main application
   - `requirements.txt` - Dependencies

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python minigui.py
   ```

## Usage

### Getting Started
1. **Launch the IDE**: Run `python minigui.py`
2. **Write Code**: Use the code editor to write your program
3. **Compile**: Click "Compile and Run" to process your code
4. **View Output**: Check the output panel for results, errors, and intermediate code

### Example Program
```c
# Mini Compiler - Example Program
int x = 10;
int y = 5;
bool flag = true;

# Arithmetic operations
int result = x + y * 2;

# Conditional statement
if (result > 15) {
    print(result);
}

# While loop
while (x > 0) {
    x = x - 1;
    print(x);
}
```

### File Operations
- **New File**: `Ctrl+N` or File → New
- **Open File**: `Ctrl+O` or File → Open
- **Save File**: `Ctrl+S` or File → Save
- **Save As**: `Ctrl+Shift+S` or File → Save As

## Project Structure

```
mini-compiler-ide/
├── minigui.py           # Main application
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Architecture

### Single-File Design
- **`minigui.py`**: Complete compiler and GUI implementation
- **Integrated Components**: Lexer, parser, symbol table, and GUI in one file
- **Easy to Use**: No complex setup or multiple files

### Compiler Pipeline
1. **Lexical Analysis**: Source code → Tokens
2. **Syntax Analysis**: Tokens → Parse tree
3. **Semantic Analysis**: Type checking and symbol table management
4. **Code Generation**: Intermediate representation
5. **Output**: Formatted results and error messages

## Language Grammar

### Data Types
```c
int variable_name = value;     // Integer declaration
bool flag = true;             // Boolean declaration
```

### Expressions
```c
x = 5 + 3 * 2;                // Arithmetic
result = (x > 10) && (y < 5); // Logical
```

### Control Structures
```c
if (condition) {
    statements;
} else {
    statements;
}

while (condition) {
    statements;
}
```

### I/O Operations
```c
print(variable_name);         // Print variable value
```

## Error Handling

The compiler provides comprehensive error reporting:
- **Lexical Errors**: Invalid characters and tokens
- **Syntax Errors**: Grammar violations and unexpected tokens
- **Semantic Errors**: Type mismatches and undeclared variables
- **Runtime Errors**: Division by zero and invalid operations

## Development

### Running Tests
```bash
# Install development dependencies
pip install pytest

# Run tests (when implemented)
pytest tests/
```

### Code Formatting
```bash
# Install formatting tools
pip install black flake8

# Format code
black *.py

# Check code quality
flake8 *.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Built with [PLY (Python Lex-Yacc)](https://www.dabeaz.com/ply/)
- GUI implemented with [Tkinter](https://docs.python.org/3/library/tkinter.html)
- Inspired by compiler construction principles and educational projects

## Support

For issues, questions, or contributions, please:
1. Check the existing issues
2. Create a new issue with detailed description
3. Provide sample code for bug reports
4. Include system information (OS, Python version)

---

**Mini Compiler IDE** - A modern, educational compiler implementation with a professional IDE interface.
