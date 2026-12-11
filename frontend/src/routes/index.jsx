import { createFileRoute } from "@tanstack/react-router";
import { Dashboard } from "@/features/erp/dashboard";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/")({
    head: () => pageHead("Dashboard"),
    component: Dashboard,
});
