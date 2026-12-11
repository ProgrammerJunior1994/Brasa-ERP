import { createFileRoute } from "@tanstack/react-router";
import { Inventory } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/inventario")({
    head: () => pageHead("Inventario"),
    component: Inventory,
});
