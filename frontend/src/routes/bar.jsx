import { createFileRoute } from "@tanstack/react-router";
import { Kitchen } from "@/features/erp/operations";
import { pageHead } from "@/features/erp/meta";
export const Route = createFileRoute("/bar")({ head: () => pageHead("Bar"), component: Bar });
function Bar() {
    return <Kitchen bar/>;
}
