import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Dashboard from '../views/Dashboard.vue'
import Products from '../views/Products.vue'
import Cart from '../views/Cart.vue'
import Orders from '../views/Orders.vue'
import Events from '../views/Events.vue'
import Users from '../views/Users.vue'

const routes = [
  { path: '/login', name: 'login', component: Login, meta: { public: true } },
  { path: '/', name: 'dashboard', component: Dashboard },
  { path: '/products', name: 'products', component: Products },
  { path: '/events', name: 'events', component: Events },
  { path: '/cart', name: 'cart', component: Cart },
  { path: '/orders', name: 'orders', component: Orders },
  { path: '/users', name: 'users', component: Users, meta: { admin: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 全局守卫：未登录跳 /login，非管理员访问管理页跳 /
router.beforeEach(to => {
  const token = localStorage.getItem('token')

  if (!to.meta.public && !token) {
    return { name: 'login' }
  }

  if (to.meta.admin) {
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    if (user.role !== 'admin') {
      return { name: 'dashboard' }
    }
  }
})

export default router
