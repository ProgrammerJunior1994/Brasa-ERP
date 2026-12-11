import { createFileRoute } from "@tanstack/react-router";
import { Orders } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/comandas")({
    head: () => pageHead("Comandas"),
    component: Orders,
});
