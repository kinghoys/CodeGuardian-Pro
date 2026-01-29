"""
Event Graph Analyzer
Tracks data flow from sources (user input) to sinks (database, system calls).
Inspired by Snyk DeepCode's event graph approach.
"""

import re
from typing import List, Dict, Optional, Set
from dataclasses import dataclass

@dataclass
class DataFlowNode:
    """Represents a node in the data flow graph"""
    node_id: str
    line: int
    type: str  # 'source', 'sanitizer', 'sink', 'transform'
    code: str
    variable: str
    description: str

@dataclass
class DataFlowEdge:
    """Represents a flow from one node to another"""
    from_node: str
    to_node: str
    variable: str

class EventGraphAnalyzer:
    """
    Analyzes code to build event graphs showing data flow.
    Focuses on security-critical paths: user input → database/system.
    """
    
    # Security-sensitive sources (user input)
    SOURCES = [
        r'request\.(GET|POST|args|form|json|data)',  # Web frameworks
        r'input\(',  # User input
        r'sys\.argv',  # Command line args
        r'os\.environ',  # Environment variables
        r'open\(',  # File input
    ]
    
    # Security-sensitive sinks (potential vulnerabilities)
    SINKS = [
        r'execute\(',  # SQL execution
        r'cursor\.execute',
        r'eval\(',  # Code evaluation
        r'exec\(',
        r'os\.system\(',  # System commands
        r'subprocess\.',
        r'open\(.+[\'"]w',  # File write
    ]
    
    # Sanitizers (security functions)
    SANITIZERS = [
        r'escape\(',
        r'sanitize\(',
        r'validate\(',
        r'str\(',  # Type conversion
        r'int\(',
        r'float\(',
        r're\.escape\(',
    ]
    
    def __init__(self):
        self.nodes: List[DataFlowNode] = []
        self.edges: List[DataFlowEdge] = []
        self.variables: Dict[str, str] = {}  # var_name -> node_id
    
    def analyze(self, code: str, language: str = "python") -> Dict:
        """
        Analyze code and build event graph.
        
        Returns:
            {
                "nodes": [],
                "edges": [],
                "vulnerabilities": [],
                "mermaid_diagram": str
            }
        """
        if language.lower() != "python":
            return {
                "nodes": [],
                "edges": [],
                "vulnerabilities": [],
                "mermaid_diagram": "graph LR\n  A[Only Python supported]",
                "message": "Event graphs currently support Python only"
            }
        
        self.nodes = []
        self.edges = []
        self.variables = {}
        
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Detect sources
            for pattern in self.SOURCES:
                if re.search(pattern, line):
                    var_name = self._extract_variable(line)
                    if var_name:
                        node_id = f"source_{i}"
                        self.nodes.append(DataFlowNode(
                            node_id=node_id,
                            line=i,
                            type='source',
                            code=line,
                            variable=var_name,
                            description=f"User input: {var_name}"
                        ))
                        self.variables[var_name] = node_id
            
            # Detect sanitizers
            for pattern in self.SANITIZERS:
                if re.search(pattern, line):
                    var_name = self._extract_variable(line)
                    if var_name:
                        node_id = f"sanitizer_{i}"
                        self.nodes.append(DataFlowNode(
                            node_id=node_id,
                            line=i,
                            type='sanitizer',
                            code=line,
                            variable=var_name,
                            description=f"Sanitization: {var_name}"
                        ))
                        
                        # Link to source if variable exists
                        for input_var in self._find_variables_in_line(line):
                            if input_var in self.variables:
                                self.edges.append(DataFlowEdge(
                                    from_node=self.variables[input_var],
                                    to_node=node_id,
                                    variable=input_var
                                ))
                        
                        self.variables[var_name] = node_id
            
            # Detect sinks
            for pattern in self.SINKS:
                if re.search(pattern, line):
                    node_id = f"sink_{i}"
                    sink_type = "SQL" if "execute" in line else "System" if "system" in line else "Code Exec"
                    self.nodes.append(DataFlowNode(
                        node_id=node_id,
                        line=i,
                        type='sink',
                        code=line,
                        variable='',
                        description=f"{sink_type} execution"
                    ))
                    
                    # Link to previous nodes
                    for var in self._find_variables_in_line(line):
                        if var in self.variables:
                            self.edges.append(DataFlowEdge(
                                from_node=self.variables[var],
                                to_node=node_id,
                                variable=var
                            ))
            
            # Detect variable assignments (track f-strings and expressions)
            if '=' in line and not any(op in line for op in ['==', '!=', '>=', '<=']):
                var_name = self._extract_variable(line)
                if var_name:
                    # Check if this line uses other tracked variables
                    used_vars = self._find_variables_in_line(line)
                    for used_var in used_vars:
                        if used_var in self.variables and used_var != var_name:
                            # Create transform node for assignments that use tracked variables
                            node_id = f"transform_{i}"
                            self.nodes.append(DataFlowNode(
                                node_id=node_id,
                                line=i,
                                type='transform',
                                code=line,
                                variable=var_name,
                                description=f"Transform: {var_name}"
                            ))
                            
                            # Link from source variable
                            self.edges.append(DataFlowEdge(
                                from_node=self.variables[used_var],
                                to_node=node_id,
                                variable=used_var
                            ))
                            
                            # Update variable mapping to this transform
                            self.variables[var_name] = node_id
                            break
        
        # Detect vulnerabilities (source → sink without sanitizer)
        vulnerabilities = self._find_vulnerabilities()
        
        # Generate Mermaid diagram
        mermaid = self._generate_mermaid()
        
        return {
            "nodes": [
                {
                    "id": n.node_id,
                    "line": n.line,
                    "type": n.type,
                    "code": n.code,
                    "description": n.description
                }
                for n in self.nodes
            ],
            "edges": [
                {"from": e.from_node, "to": e.to_node, "variable": e.variable}
                for e in self.edges
            ],
            "vulnerabilities": vulnerabilities,
            "mermaid_diagram": mermaid
        }
    
    def _extract_variable(self, line: str) -> Optional[str]:
        """Extract variable name from assignment"""
        match = re.match(r'\s*(\w+)\s*=', line)
        return match.group(1) if match else None
    
    def _find_variables_in_line(self, line: str) -> Set[str]:
        """Find all variable references in a line"""
        # Simple regex to find identifiers
        return set(re.findall(r'\b([a-zA-Z_]\w*)\b', line))
    
    def _find_vulnerabilities(self) -> List[Dict]:
        """Find dangerous paths: source → sink without sanitizer"""
        vulnerabilities = []
        
        for sink_node in [n for n in self.nodes if n.type == 'sink']:
            # Trace back from sink to find sources
            path = self._trace_path_to_sources(sink_node.node_id)
            
            for source_path in path:
                has_sanitizer = any(n.type == 'sanitizer' for n in source_path)
                
                if not has_sanitizer:
                    source = source_path[0]
                    sink = source_path[-1]
                    vulnerabilities.append({
                        "severity": "High",
                        "type": "Taint Flow",
                        "source": source.description,
                        "source_line": source.line,
                        "sink": sink.description,
                        "sink_line": sink.line,
                        "path_length": len(source_path),
                        "message": f"Unsanitized data flows from {source.description} (line {source.line}) to {sink.description} (line {sink.line})"
                    })
        
        return vulnerabilities
    
    def _trace_path_to_sources(self, node_id: str) -> List[List[DataFlowNode]]:
        """Trace backwards from a node to find all source paths"""
        paths = []
        
        def dfs(current_id: str, path: List[DataFlowNode]):
            current_node = next((n for n in self.nodes if n.node_id == current_id), None)
            if not current_node:
                return
            
            new_path = [current_node] + path
            
            # Find incoming edges
            incoming = [e for e in self.edges if e.to_node == current_id]
            
            if not incoming:
                # Reached a source or dead end
                if current_node.type == 'source':
                    paths.append(new_path)
                return
            
            for edge in incoming:
                dfs(edge.from_node, new_path)
        
        dfs(node_id, [])
        return paths
    
    def _generate_mermaid(self) -> str:
        """Generate Mermaid diagram syntax"""
        if not self.nodes:
            return "graph LR\n  A[No data flow detected]"
        
        lines = ["graph TD"]
        
        # Add nodes
        for node in self.nodes:
            shape_start, shape_end = self._get_node_shape(node.type)
            label = f"{node.description}\\nLine {node.line}"
            lines.append(f"  {node.node_id}{shape_start}\"{label}\"{shape_end}")
        
        # Add edges
        for edge in self.edges:
            lines.append(f"  {edge.from_node} -->|{edge.variable}| {edge.to_node}")
        
        # Add styling
        lines.append("")
        lines.append("  classDef sourceStyle fill:#f9f,stroke:#333,stroke-width:2px")
        lines.append("  classDef sinkStyle fill:#f99,stroke:#333,stroke-width:2px")
        lines.append("  classDef sanitizerStyle fill:#9f9,stroke:#333,stroke-width:2px")
        
        for node in self.nodes:
            if node.type == 'source':
                lines.append(f"  class {node.node_id} sourceStyle")
            elif node.type == 'sink':
                lines.append(f"  class {node.node_id} sinkStyle")
            elif node.type == 'sanitizer':
                lines.append(f"  class {node.node_id} sanitizerStyle")
        
        return "\n".join(lines)
    
    def _get_node_shape(self, node_type: str) -> tuple:
        """Get Mermaid node shape delimiters"""
        shapes = {
            'source': ('[', ']'),      # Rectangle
            'sink': ('[[', ']]'),      # Subroutine
            'sanitizer': ('(', ')'),   # Rounded
            'transform': ('{', '}'),   # Diamond
        }
        return shapes.get(node_type, ('[', ']'))

if __name__ == "__main__":
    # Test
    analyzer = EventGraphAnalyzer()
    
    test_code = '''
user_input = request.GET['id']
query = f"SELECT * FROM users WHERE id = {user_input}"
cursor.execute(query)

sanitized = escape(user_input)
safe_query = f"SELECT * FROM users WHERE id = {sanitized}"
cursor.execute(safe_query)
'''
    
    result = analyzer.analyze(test_code, "python")
    
    print("=" * 60)
    print("Event Graph Analysis")
    print("=" * 60)
    print(f"Nodes: {len(result['nodes'])}")
    print(f"Edges: {len(result['edges'])}")
    print(f"Vulnerabilities: {len(result['vulnerabilities'])}")
    print("\nMermaid Diagram:")
    print(result['mermaid_diagram'])
    
    if result['vulnerabilities']:
        print("\n⚠️  Vulnerabilities:")
        for v in result['vulnerabilities']:
            print(f"  - {v['message']}")
