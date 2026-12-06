import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import Products from '../views/Products.vue'
import Cart from '../views/Cart.vue'
import Orders from '../views/Orders.vue'
import Events from '../views/Events.vue'

const routes = [
  { path: '/', name: 'dashboard', component: Dashboard },
  { path: '/products', name: 'products', component: Products },
  { path: '/cart', name: 'cart', component: Cart },
  { path: '/orders', name: 'orders', component: Orders },
  { path: '/events', name: 'events', component: Events },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
