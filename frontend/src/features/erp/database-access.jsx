import { Link } from "@tanstack/react-router";
import { Button } from "@/components/ui/button";

export function DatabaseAccessNotice({ module }) {
    return (
        <section className="panel max-w-xl p-8">
            <h1 className="page-title">Inicia sesión para usar {module}</h1>
            <p className="page-subtitle mb-5">
                Estos datos se cargan desde la base de datos de tu restaurante.
            </p>
            <Button asChild>
                <Link to="/auth">Iniciar sesión o crear cuenta</Link>
            </Button>
        </section>
    );
}
