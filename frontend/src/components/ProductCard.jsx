import { useAuth } from '../context/AuthContext'

export default function ProductCard({ product, onBuy }) {
  const { user } = useAuth()
  const soldOut = product.stock === 0

  return (
    <article className="card">
      <span className="badge">{product.category.name}</span>
      <h3>{product.title}</h3>
      <p>
        {product.artist_or_brand}
        {product.release_year && ` (${product.release_year})`}
      </p>
      <p className="price">${Number(product.price).toFixed(2)}</p>
      <p>{soldOut ? 'Out of stock' : `${product.stock} in stock`}</p>

      {/* Admins manage stock in the panel, so they get no Buy button */}
      {user?.role !== 'admin' && (
        <button disabled={soldOut} onClick={() => onBuy(product)}>
          {soldOut ? 'Sold out' : 'Buy Now'}
        </button>
      )}
    </article>
  )
}