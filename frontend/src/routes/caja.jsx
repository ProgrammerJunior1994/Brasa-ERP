import { createFileRoute } from "@tanstack/react-router";
import { Cash } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/caja")({ head: () => pageHead("Caja"), component: Cash });
