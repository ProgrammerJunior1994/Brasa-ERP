import { createFileRoute } from "@tanstack/react-router";
import { Reports } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/reportes")({
    head: () => pageHead("Reportes"),
    component: Reports,
});
