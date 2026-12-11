export const products = [
    { id: 1, name: "Hamburguesa clásica", category: "Hamburguesas", price: 129, image: 0, stock: 64 },
    { id: 2, name: "Doble cheeseburger", category: "Hamburguesas", price: 179, image: 0, stock: 48 },
    { id: 3, name: "Papas a la francesa", category: "Extras", price: 59, image: 1, stock: 120 },
    { id: 4, name: "Refresco de cola", category: "Bebidas", price: 39, image: 2, stock: 85 },
    { id: 5, name: "Brownie con helado", category: "Postres", price: 89, image: 3, stock: 22 },
    { id: 6, name: "Combo clásico", category: "Combos", price: 199, image: 0, stock: 40 },
    { id: 7, name: "Hamburguesa BBQ", category: "Hamburguesas", price: 159, image: 0, stock: 35 },
    { id: 8, name: "Limonada natural", category: "Bebidas", price: 49, image: 2, stock: 8 },
];
export function orderTotal(items) {
    return items.reduce((sum, item) => sum + item.quantity * item.price, 0);
}
export function money(value) {
    return new Intl.NumberFormat("es-MX", {
        style: "currency",
        currency: "MXN",
        maximumFractionDigits: 2,
    }).format(value);
}
export function nextStatus(status) {
    if (status === "Pendiente") {
        return "Preparando";
    }
    if (status === "Preparando") {
        return "Lista";
    }
    if (status === "Lista") {
        return "Entregada";
    }
    return status;
}
export const initialOrders = [
    {
        id: 1048,
        table: "Mesa 05",
        waiter: "Ana García",
        items: [
            { productId: 2, name: "Doble cheeseburger", quantity: 2, price: 179, note: "Sin cebolla" },
            { productId: 4, name: "Refresco de cola", quantity: 2, price: 39, note: "" },
        ],
        status: "Preparando",
        time: "12:32",
        paid: false,
    },
    {
        id: 1047,
        table: "Mesa 12",
        waiter: "Carlos López",
        items: [{ productId: 6, name: "Combo clásico", quantity: 3, price: 199, note: "" }],
        status: "Pendiente",
        time: "12:29",
        paid: false,
    },
    {
        id: 1046,
        table: "Para llevar",
        waiter: "Caja",
        items: [{ productId: 1, name: "Hamburguesa clásica", quantity: 2, price: 129, note: "" }],
        status: "Lista",
        time: "12:25",
        paid: false,
    },
    {
        id: 1045,
        table: "Mesa 03",
        waiter: "María Torres",
        items: [{ productId: 7, name: "Hamburguesa BBQ", quantity: 2, price: 159, note: "" }],
        status: "Entregada",
        time: "12:21",
        paid: false,
    },
    {
        id: 1044,
        table: "Mesa 08",
        waiter: "Ana García",
        items: [{ productId: 6, name: "Combo clásico", quantity: 2, price: 199, note: "" }],
        status: "Entregada",
        time: "12:18",
        paid: true,
    },
];
export const sales = [
    { hour: "09:00", today: 1100, yesterday: 600 },
    { hour: "10:00", today: 2100, yesterday: 1600 },
    { hour: "11:00", today: 1800, yesterday: 2400 },
    { hour: "12:00", today: 4100, yesterday: 1900 },
    { hour: "13:00", today: 5700, yesterday: 4200 },
    { hour: "14:00", today: 4800, yesterday: 3700 },
    { hour: "15:00", today: 6700, yesterday: 4300 },
    { hour: "16:00", today: 5300, yesterday: 3900 },
    { hour: "17:00", today: 6200, yesterday: 4600 },
    { hour: "18:00", today: 5400, yesterday: 4000 },
    { hour: "19:00", today: 7100, yesterday: 4800 },
    { hour: "20:00", today: 6400, yesterday: 4300 },
];
