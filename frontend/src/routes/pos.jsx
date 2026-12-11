import { createFileRoute } from "@tanstack/react-router";
import { POS } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/pos")({
    head: () => pageHead("Punto de venta"),
    component: POS,
});
