import { useState } from 'react'
import api, { getErrorMessage } from '../api/axios'

const emptyForm = {
  title: '',
  artist_or_brand: '',
  price: '',
  stock: '',
  category_id: '',
  release_year: '',
}

export default function AdminPanel({ products, categories, onChange }) {
  const [form, setForm] = useState(emptyForm)
  const [message, setMessage] = useState('')

  // One function handles every input, using the input's name
  function handleChange(event) {
    setForm({ ...form, [event.target.name]: event.target.value })
  }

  // Runs an API call, shows the result, then reloads the products
  async function run(action, successText) {
    try {
      await action()
      setMessage(successText)
      onChange()
      return true
    } catch (err) {
      setMessage(getErrorMessage(err))
      return false
    }
  }

  async function handleAdd(event) {
    event.preventDefault()
    const newProduct = {
      ...form,
      stock: Number(form.stock),
      category_id: Number(form.category_id),
      release_year: form.release_year ? Number(form.release_year) : null,
    }
    const saved = await run(
      () => api.post('/products', newProduct),
      'Product added',
    )
    if (saved) setForm(emptyForm)
  }

  return (
    <section className="panel">
      <h2>Inventory Management</h2>
      {message && <p>{message}</p>}

      <form className="row" onSubmit={handleAdd}>
        <input name="title" placeholder="Title" value={form.title}
          onChange={handleChange} required />
        <input name="artist_or_brand" placeholder="Artist or brand"
          value={form.artist_or_brand} onChange={handleChange} required />
        <input name="price" type="number" step="0.01" min="0.01"
          placeholder="Price" value={form.price} onChange={handleChange} required />
        <input name="stock" type="number" min="0" placeholder="Stock"
          value={form.stock} onChange={handleChange} required />
        <input name="release_year" type="number" placeholder="Year (optional)"
          value={form.release_year} onChange={handleChange} />
        <select name="category_id" value={form.category_id}
          onChange={handleChange} required>
          <option value="">Category</option>
          {categories.map((c) => (
            <option key={c.id} value={c.id}>{c.name}</option>
          ))}
        </select>
        <button type="submit">Add product</button>
      </form>

      {products.map((product) => (
        <InventoryRow
          // a new key resets the inputs when the saved values change
          key={`${product.id}-${product.price}-${product.stock}`}
          product={product}
          run={run}
        />
      ))}
    </section>
  )
}

// One line per product: edit price and stock, or delete
function InventoryRow({ product, run }) {
  const [price, setPrice] = useState(product.price)
  const [stock, setStock] = useState(product.stock)
  const url = `/products/${product.id}`

  function handleSave(event) {
    event.preventDefault()
    run(() => api.put(url, { price, stock: Number(stock) }), 'Product updated')
  }

  function handleDelete() {
    if (window.confirm(`Delete ${product.title}?`)) {
      run(() => api.delete(url), 'Product deleted')
    }
  }

  return (
    <form className="row" onSubmit={handleSave}>
      <strong className="grow">{product.title}</strong>
      <label>
        Price{' '}
        <input type="number" step="0.01" min="0.01" value={price}
          onChange={(e) => setPrice(e.target.value)} required />
      </label>
      <label>
        Stock{' '}
        <input type="number" min="0" value={stock}
          onChange={(e) => setStock(e.target.value)} required />
      </label>
      <button type="submit">Save</button>
      <button type="button" className="danger" onClick={handleDelete}>
        Delete
      </button>
    </form>
  )
}