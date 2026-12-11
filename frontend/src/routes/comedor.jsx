import { createFileRoute } from "@tanstack/react-router";
import { Dining } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/comedor")({
    head: () => pageHead("Comedor"),
    component: Dining,
});
