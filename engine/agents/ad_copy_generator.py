class AdCopyGenerator:
    """
    Generates high-converting Moroccan E-commerce ad copies.
    """
    def generate(self, product_name, price, category_name):
        # Professional Darija/French blend used in Moroccan social ads
        templates = [
            (
                f"*OFFRE EXCLUSIVE: {product_name}*\n\n"
                f"Bghiti t-investi f l-meilleur produit? \n"
                f"Ha l-solution bin yedik! {product_name} b wahed l-prix khayali!\n\n"
                f"*Prix:* {price} MAD\n"
                f"*Livraison:* Gratuite partout au Maroc 🇲🇦\n"
                f"*Paiement:* Cash on Delivery (Hta tched l-produit)\n\n"
                f"Dghya t-commander hna: [Lien/WhatsApp]"
            ),
            (
                f"*JIDID: {product_name}*\n\n"
                f"Kifma dima, l-quality w l-prix l-mounasib!\n"
                f"Produit li mtloub bzaf f {category_name.replace('_', ' ')}.\n\n"
                f"*Prix:* {price} MAD\n"
                f"Produit Original\n"
                f"Livraison Rapide\n\n"
                f"Sift lina message f WhatsApp bach t-commander!"
            )
        ]
        return templates

    def get_offline_copy(self, product_name, price):
        # Simple fallback if AI is down
        return (
            f"*Annonce {product_name}*\n\n"
            f"Disponible maintenant à {price} MAD!\n"
            f"Livraison Rapide 🇲🇦\n"
            "Paiement à la livraison (COD)."
        )
