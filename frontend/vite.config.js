import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// Proxy /api → BE khi chạy dev, để FE và BE coi như cùng origin (không vướng CORS).
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  return {
    plugins: [react(), tailwindcss()],
    server: {
      port: 5173,
      // 127.0.0.1 thay vì localhost: Node 17+ phân giải localhost ra ::1 (IPv6), còn server.py chỉ nghe IPv4 → 502
      proxy: { '/api': { target: env.VITE_BE_URL || 'http://127.0.0.1:8000', changeOrigin: true } },
    },
    // build ra dist/ với đường dẫn tương đối để BE phục vụ tĩnh ở bất kỳ prefix nào
    base: './',
  }
})
