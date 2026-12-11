import { createFileRoute } from "@tanstack/react-router";
import { Kitchen } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/cocina")({
    head: () => pageHead("Cocina"),
    component: Kitchen,
});
