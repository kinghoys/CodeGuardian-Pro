"""
CodeGuardian Pro - Streamlit UI with Event Graphs
"""

import streamlit as st
import sys
import os

# Add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from orchestrator import ReviewOrchestrator
from streamlit_mermaid import st_mermaid

st.set_page_config(
    page_title="CodeGuardian Pro",
    page_icon="🛡️",
    layout="wide"
)

# Initialize orchestrator
@st.cache_resource
def get_orchestrator():
    return ReviewOrchestrator()

orchestrator = get_orchestrator()

# Header
st.title("🛡️ CodeGuardian Pro")
st.markdown("**AI-Powered Code Review System** | Multi-Language | Security-First | Event Graph Analysis")

# Sidebar
with st.sidebar:
    st.header("About")
    st.info("""
    **CodeGuardian Pro** combines:
    - 🔍 Semgrep security scanning
    - 🤖 Multi-LLM AI review (Gemini + GPT-4 + Claude)
    - 📋 Best practices enforcement
    - 🌊 Event graph visualization (NEW!)
    - 🔄 Code refactoring suggestions
    """)
    
    st.header("Supported Languages")
    langs = "Python, JavaScript, TypeScript, Java, Go, C++, Ruby, PHP, C#"
    st.success(langs)
    
    st.header("Phase 1 Complete! 🎉")
    st.markdown("""
    ✅ Multi-LLM Consensus  
    ✅ Confidence Scoring  
    ✅ Event Graph Visualizer  
    ✅ Vector RAG  
    ✅ Issue Deduplication  
    """)

# Main area
tab1, tab2 = st.tabs(["📝 Review Code", "📊 About"])

with tab1:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Input Code")
        
        # File upload or paste
        upload_method = st.radio("Input method:", ["Paste Code", "Upload File"])
        
        if upload_method == "Upload File":
            uploaded_file = st.file_uploader("Choose a file", type=['py', 'js', 'ts', 'java', 'go', 'cpp', 'rb', 'php', 'cs'])
            if uploaded_file:
                code = uploaded_file.read().decode()
                file_name = uploaded_file.name
            else:
                code = None
                file_name = "code.py"
        else:
            code = st.text_area("Paste your code here:", height=400, value="""def calculate_average(numbers):
    total = sum(numbers)
    return total / len(numbers)

def process_data(items=[]):
    for item in items:
        items.append(item * 2)
    return items
""")
            file_name = st.text_input("File name (for language detection):", "code.py")
        
        if st.button("🔍 Analyze Code", type="primary", use_container_width=True):
            if code:
                with st.spinner("Analyzing..."):
                    results = orchestrator.review_code(code, file_name)
                    st.session_state['results'] = results
            else:
                st.error("Please provide code to analyze")
    
    with col2:
        st.subheader("Review Results")
        
        if 'results' in st.session_state:
            results = st.session_state['results']
            
            if 'error' in results:
                st.error(results['error'])
            else:
                # Metrics
                col_a, col_b, col_c, col_d = st.columns(4)
                col_a.metric("Language", results['language'])
                col_b.metric("Lines of Code", results['loc'])
                col_c.metric("Issues Found", results['total_issues'])
                
                # Confidence score (NEW!)
                llm_review = results.get('llm_review', {})
                confidence = llm_review.get('confidence', 0)
                confidence_color = "🟢" if confidence >= 80 else "🟡" if confidence >= 60 else "🔴"
                col_d.metric("AI Confidence", f"{confidence_color} {confidence:.0f}%")
                
                # Consensus details (if available)
                consensus = llm_review.get('consensus_details', {})
                if consensus.get('providers_used', 0) > 1:
                    st.info(f"**Multi-LLM Consensus**: {consensus.get('agreement', 'N/A')} ({consensus['providers_used']} AI models)")

                
                # Event Graph (NEW!)
                event_graph = results.get('event_graph', {})
                if event_graph.get('nodes'):
                    st.markdown("### 🌊 Data Flow Analysis")
                    
                    # Show vulnerabilities
                    vulns = event_graph.get('vulnerabilities', [])
                    if vulns:
                        st.error(f"**⚠️ {len(vulns)} Security Flow Issue(s) Detected**")
                        for v in vulns:
                            with st.expander(f"🔴 {v['type']}: {v['message'][:60]}..."):
                                st.markdown(f"**Severity**: {v['severity']}")
                                st.markdown(f"**Source**: {v['source']} (Line {v['source_line']})")
                                st.markdown(f"**Sink**: {v['sink']} (Line {v['sink_line']})")
                                st.markdown(f"**Path Length**: {v['path_length']} nodes")
                    else:
                        st.success("✅ No unsanitized data flows detected")
                    
                    # Show Mermaid diagram (VISUAL!)
                    st.markdown("**Visual Data Flow:**")
                    st_mermaid(event_graph['mermaid_diagram'], height=300)
                    
                    st.caption("🟣 Purple = User Input | 🔴 Red = Dangerous Sink | 🟢 Green = Sanitizer")
                
                # Deduplicated Issues (NEW!)
                dedup_issues = results.get('deduplicated_issues', [])
                dedup_stats = results.get('dedup_stats', {})
                
                if dedup_issues:
                    st.markdown("### 🎯 All Issues (Deduplicated)")
                    
                    # Show deduplication stats
                    if dedup_stats.get('duplicates_removed', 0) > 0:
                        st.success(f"✨ Removed {dedup_stats['duplicates_removed']} duplicate(s), merged {dedup_stats['merged_count']} issue(s)")
                    
                    for issue in dedup_issues:
                        severity_emoji = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🔵", "Info": "⚪"}.get(issue['severity'], "⚪")
                        
                        with st.expander(f"{severity_emoji} [{issue['severity']}] {issue['title']} (Line {issue['line']})"):
                            st.markdown(f"**Type**: {issue['type']}")
                            st.markdown(f"**Explanation**: {issue['explanation']}")
                            st.markdown(f"**Suggestion**: {issue['suggestion']}")
                            
                            # Show which sources detected this
                            if issue.get('merged_from'):
                                sources = ', '.join(issue['merged_from'])
                                st.caption(f"📊 Detected by: {sources}")
                            else:
                                st.caption(f"📊 Source: {issue['source']}")
                
                # Semgrep Findings
                st.markdown("### 🔐 Security Scan (Semgrep)")
                if results['semgrep_findings']:
                    for finding in results['semgrep_findings']:
                        severity = finding.get('severity', 'INFO')
                        color = {"ERROR": "🔴", "WARNING": "🟡", "INFO": "🔵"}.get(severity, "⚪")
                        st.markdown(f"{color} **Line {finding.get('line')}**: {finding.get('message')}")
                else:
                    st.success("✅ No security issues detected")
                
                # LLM Review
                st.markdown("### 🤖 AI Review")
                st.info(llm_review['summary'])
                
                if llm_review.get('issues'):
                    st.markdown("**Issues & Suggestions:**")
                    for issue in llm_review['issues']:
                        with st.expander(f"[{issue['severity']}] {issue['title']} (Line {issue['line']})"):
                            st.markdown(f"**Type**: {issue['type']}")
                            st.markdown(f"**Explanation**: {issue['explanation']}")
                            st.markdown(f"**Suggestion**: {issue['suggestion']}")
                
                # Refactored Code
                if llm_review.get('refactored_code'):
                    st.markdown("### ✨ Refactored Code")
                    st.code(llm_review['refactored_code'], language=results['language'].lower())
        else:
            st.info("👈 Enter code and click 'Analyze' to see results")

with tab2:
    st.markdown("""
    ## CodeGuardian Pro
    
    **Version**: 2.0.0 (Phase 1 Complete! 🎉)
    
    ### Architecture
    - **Multi-Language Parsing**: Detects 14+ programming languages
    - **Semgrep Integration**: OWASP Top 10 + language-specific rules
    - **Advanced AI**: Multi-LLM consensus with confidence scoring
    - **Vector RAG**: Semantic search for coding standards
    - **Event Graph Analysis**: Visual data flow tracking (Snyk-inspired)
    - **Deduplication**: Merge overlapping issues from multiple sources
    - **Hallucination Reduction**: JSON schema validation + cross-checking
    
    ### What's New in v2.0
    - ✅ **Multi-LLM Consensus**: Query multiple AI models simultaneously
    - ✅ **Confidence Scoring**: See AI certainty (60-100%)
    - ✅ **Event Graph Visualizer**: Track data from input → output
    - ✅ **Vector RAG**: Context-aware coding standards (71% relevance)
    - ✅ **Issue Deduplication**: Merge Semgrep + LLM + Event Graph findings
    
    ### Roadmap
    - ✅ Phase 1: Core review engine ← **COMPLETE!**
    - 🔄 Phase 2: GitHub PR integration (next!)
    - 🔄 Phase 3: Cross-repo context
    - 🔄 Phase 4: Learning & personalization
    """)

st.markdown("---")
st.caption("Built with ❤️ using Gemini, Semgrep, and cutting-edge research")
