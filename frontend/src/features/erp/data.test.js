import { describe, it, expect } from "vitest";
import { orderTotal, nextStatus } from "./data";
describe("Order operations", () => {
    it("calculates quantities and final totals for orders", () => {
        expect(orderTotal([
            { productId: 1, name: "Producto", quantity: 2, price: 129, note: "" },
            { productId: 2, name: "Bebida", quantity: 1, price: 39, note: "" },
        ])).toBe(297);
    });
    it("moves pending orders into preparation", () => {
        expect(nextStatus("Pendiente")).toBe("Preparando");
    });
    it("moves prepared orders to ready", () => {
        expect(nextStatus("Preparando")).toBe("Lista");
    });
    it("moves ready orders to delivered", () => {
        expect(nextStatus("Lista")).toBe("Entregada");
    });
    it("keeps cancelled orders cancelled", () => {
        expect(nextStatus("Cancelada")).toBe("Cancelada");
    });
});
