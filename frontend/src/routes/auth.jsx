import { createFileRoute } from "@tanstack/react-router";
import { Auth } from "@/features/erp/auth";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/auth")({ head: () => pageHead("Acceso"), component: Auth });
