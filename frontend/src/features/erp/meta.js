export function pageHead(title) {
    const name = `${title} · Brasa ERP`;
    const description = `${title}: operación y administración de tu restaurante con Brasa ERP.`;
    return {
        meta: [
            { title: name },
            { name: "description", content: description },
            { property: "og:title", content: name },
            { property: "og:description", content: description },
            { property: "og:type", content: "website" },
            { name: "twitter:card", content: "summary_large_image" },
        ],
    };
}
