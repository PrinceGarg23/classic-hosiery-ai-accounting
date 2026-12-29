/**
 * TypeScript mirrors of the backend Pydantic schemas.
 * Keep in sync with backend/app/schemas/.
 */
export interface DashboardSummary {
  total_parties: number;
  total_items: number;
  stock_value: string; // Decimal serialised as string
  receivables: string;
  payables: string;
  sales_today: string;
  sales_this_month: string;
  low_stock_count: number;
}

export type AssistantIntent =
  | "top_selling_item"
  | "low_stock"
  | "outstanding_dues"
  | "sales_summary"
  | "help";

export interface AssistantAnswer {
  intent: AssistantIntent;
  answer: string;
  data: Record<string, unknown>;
}
