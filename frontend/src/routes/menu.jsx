import { createFileRoute } from "@tanstack/react-router";
import { DigitalMenu } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/menu")({
    head: () => pageHead("Menú digital"),
    component: DigitalMenu,
});
