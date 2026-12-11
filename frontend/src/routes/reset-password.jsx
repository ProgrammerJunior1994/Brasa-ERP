import { createFileRoute } from "@tanstack/react-router";
import { ResetPassword } from "@/features/erp/auth";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/reset-password")({
    head: () => pageHead("Restablecer contraseña"),
    component: ResetPassword,
});
