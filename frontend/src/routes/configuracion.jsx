import { createFileRoute } from "@tanstack/react-router";
import { Settings } from "@/features/erp/auth";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/configuracion")({
    head: () => pageHead("Configuración"),
    component: Settings,
});
