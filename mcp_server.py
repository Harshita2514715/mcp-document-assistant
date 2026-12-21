from mcp.server.fastmcp import FastMCP
from pydantic import Field

mcp = FastMCP("DocumentMCP", log_level="ERROR")

# In-memory documents (our fake "database")
docs = {
    "test_plan.md": "Test plan for the login feature. Covers valid and invalid logins.",
    "bug_report.md": "Bug 101: the login button stays disabled after a failed attempt.",
    "release_notes.txt": "Release 1.2 adds password reset and fixes two login bugs.",
}


@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and return it as a string.",
)
def read_document(
    doc_id: str = Field(description="Id of the document to read"),
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]


@mcp.tool(
    name="edit_document",
    description="Edit a document by replacing a string in its contents with a new string.",
)
def edit_document(
    doc_id: str = Field(description="Id of the document to edit"),
    old_str: str = Field(description="Exact text to replace; must match exactly"),
    new_str: str = Field(description="The new text to insert"),
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)
    return docs[doc_id]


if __name__ == "__main__":
    mcp.run(transport="stdio")