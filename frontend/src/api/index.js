import axios from 'axios'

const http = axios.create({
  baseURL: '/api',
  timeout: 8000,
})

// 商品
export const getProducts = () => http.get('/products/')
export const createProduct = (data) => http.post('/products/', data)

// 会话
export const createSession = () => http.post('/sessions/')
export const getSessionCart = (sessionId) => http.get(`/sessions/${sessionId}/cart`)

// 购物车
export const addCartItem = (data) => http.post('/cart/items', data)
export const removeCartItem = (itemId) => http.delete(`/cart/items/${itemId}`)

// 订单
export const createOrder = (data) => http.post('/orders/', data)
export const getOrder = (orderNo) => http.get(`/orders/${orderNo}`)

// 视觉事件
export const getEvents = (sessionId) =>
  http.get('/vision/events', { params: { session_id: sessionId } })
export const confirmEvent = (eventId, action) =>
  http.post(`/vision/events/${eventId}/confirm`, { action })
