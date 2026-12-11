import { createFileRoute } from "@tanstack/react-router";
import { Customers } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/clientes")({
    head: () => pageHead("Clientes"),
    component: Customers,
});
