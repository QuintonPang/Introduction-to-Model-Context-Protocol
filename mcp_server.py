from mcp.server.fastmcp import FastMCP
from pydantic import Field 
from mcp.server.fastmcp.prompts import base

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

@mcp.tool(name="read_doc", description="Read the contents of a document and return it as a string")
def read_doc(doc_id: str = Field(description="The ID of the document to read")) -> str:
    if doc_id in docs:
        return docs[doc_id]
    else:
        raise ValueError(f"Document with ID '{doc_id}' not found.")

@mcp.tool(name="edit_doc", description="Edit the contents of a document by replacing a string in the document contents with a new a string")    
def edit_doc(
    doc_id: str = Field(description="The ID of the document to edit"),
    old_string: str = Field(description="The text to replace. Must match exactly including whitespace"),
    new_string: str = Field(description="The new text to insert in place of the old text")
):
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    
    updated_content = docs[doc_id].replace(old_string, new_string)
    docs[doc_id] = updated_content


@mcp.resource(
    "docs://documents",
    mime_type="application/json"
)
def list_docs()->list[str]:
    return list(docs.keys())

@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain"
)
def fetch_doc(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]

@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format."
)
def format_document(
    doc_id: str = Field(description="Id of the document to format")
) -> list[base.Message]:
    prompt = f"""
Your goal is to reformat a document to be written with markdown syntax.

The id of the document you need to reformat is:
<document_id>
{doc_id}
</document_id>

Add in headers, bullet points, tables, etc as necessary. Feel free to add in structure.
Use the 'edit_document' tool to edit the document. After the document has been reformatted...
"""
    
    return [
        base.UserMessage(prompt)
    ]
    
@mcp.prompt(
    name="summarize",
    description="Summarizes the contents of the document."
)
def summarize_document(
    doc_id: str = Field(description="Id of the document to summarize")
) -> list[base.Message]:
    prompt = f"""
Your goal is to summarize the contents of a document.

The id of the document you need to summarize is:
<document_id>
{doc_id}
</document_id>

Read the document using the 'read_doc' tool, then provide a concise summary
(2-4 sentences) that captures the key points and purpose of the document.
"""

    return [
        base.UserMessage(prompt)
    ]

if __name__ == "__main__":
    mcp.run(transport="stdio")
