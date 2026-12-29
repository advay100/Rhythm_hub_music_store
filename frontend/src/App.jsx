import { useEffect, useState } from 'react'
import api, { getErrorMessage } from './api/axios'
import AdminPanel from './components/AdminPanel'
import AuthModal from './components/AuthModal'
import Navbar from './components/Navbar'
import ProductCard from './components/ProductCard'
import { useAuth } from './context/AuthContext'

export default function App() {
  const { user, logout } = useAuth()
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [search, setSearch] = useState('')
  const [categoryId, setCategoryId] = useState('')
  const [showLogin, setShowLogin] = useState(false)
  const [message, setMessage] = useState('')
  const [reloadCount, setReloadCount] = useState(0)

  // Load the categories once, when the page opens
  useEffect(() => {
    api
      .get('/categories')
      .then((response) => setCategories(response.data))
      .catch((err) => setMessage(getErrorMessage(err)))
  }, [])

  // Load products again whenever a filter changes.
  // The 300 ms wait avoids one request per key press.
  useEffect(() => {
    let cancelled = false
    const timer = setTimeout(async () => {
      try {
        const response = await api.get('/products', {
          params: {
            search: search || undefined,
            category_id: categoryId || undefined,
          },
        })
        if (!cancelled) setProducts(response.data)
      } catch (err) {
        if (!cancelled) setMessage(getErrorMessage(err))
      }
    }, 300)

    // Cleanup: forget the old request when the filter changes again
    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [search, categoryId, reloadCount])

  async function handleBuy(product) {
    if (!user) {
      setShowLogin(true)
      return
    }
    try {
      const response = await api.patch(`/products/${product.id}/buy`)
      // Swap in the updated product, so the stock changes on screen
      setProducts((current) =>
        current.map((p) => (p.id === product.id ? response.data : p)),
      )
      setMessage(`You bought ${product.title}`)
    } catch (err) {
      setMessage(getErrorMessage(err))
      if (err.response?.status === 401) {
        logout() // the token expired
        setShowLogin(true)
      }
    }
  }

  return (
    <>
      <Navbar onLoginClick={() => setShowLogin(true)} />
      <main>
        {message && <p className="message">{message}</p>}

        {user?.role === 'admin' && (
          <AdminPanel
            products={products}
            categories={categories}
            onChange={() => setReloadCount((count) => count + 1)}
          />
        )}

        <div className="row">
          <input
            className="grow"
            placeholder="Search title, artist or brand"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            value={categoryId}
            onChange={(e) => setCategoryId(e.target.value)}
          >
            <option value="">All categories</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </select>
        </div>

        <div className="grid">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} onBuy={handleBuy} />
          ))}
        </div>
        {products.length === 0 && <p>No products found.</p>}
      </main>

      {showLogin && <AuthModal onClose={() => setShowLogin(false)} />}
    </>
  )
}