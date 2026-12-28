"""
Pydantic contracts for AP document extraction.
Strict typing guarantees no malformed LLM output ever enters SQLite or ChromaDB.
"""

from typing import Literal, Optional
from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str = Field(description="Item or service description")
    quantity: Optional[float] = Field(default=None, description="Quantity billed")
    unit_price: Optional[float] = Field(default=None, description="Price per unit")
    line_total: Optional[float] = Field(default=None, description="Line total amount")


class ExtractedDocument(BaseModel):
    doc_type: Literal["INVOICE", "CREDIT_MEMO", "OTHER"] = Field(
        description="INVOICE for standard bills, CREDIT_MEMO for credits/refunds"
    )
    invoice_id: Optional[str] = Field(default=None, description="Invoice or Credit Memo number")
    vendor_name: Optional[str] = Field(default=None, description="Supplier/seller issuing the document")
    buyer_name: Optional[str] = Field(default=None, description="Customer/company being billed")
    invoice_date: Optional[str] = Field(default=None, description="Document date in YYYY-MM-DD format if present")
    due_date: Optional[str] = Field(default=None, description="Payment due date in YYYY-MM-DD format if present")
    po_number: Optional[str] = Field(default=None, description="Purchase Order number if present")
    currency: Literal["USD", "EUR", "GBP", "INR", "OTHER"] = Field(
        description="3-letter ISO currency code"
    )
    subtotal: Optional[float] = Field(default=None, description="Amount before tax (HT / Subtotal)")
    tax_amount: Optional[float] = Field(default=None, description="Tax / VAT / TVA amount")
    total_amount: Optional[float] = Field(default=None, description="Final total amount due (TTC / Total)")
    page_marker: Optional[str] = Field(default=None, description="Page indicator if printed, e.g. '1/2' or 'Page 1'")
    language: Literal["en", "fr", "other"] = Field(description="Primary language of the document")
    line_items: list[LineItem] = Field(default_factory=list, description="Extracted line items")
    confidence: float = Field(ge=0.0, le=1.0, description="Extraction confidence from 0.0 to 1.0")
    notes: Optional[str] = Field(default=None, description="Any ambiguity, missing total, or continuation note")