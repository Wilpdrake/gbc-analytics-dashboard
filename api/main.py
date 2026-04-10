from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

@app.get("/", response_class=HTMLResponse)
async def index():
    res = supabase.table("orders").select("*").execute()
    data = res.data
    
    # Считаем общую выручку для красоты
    total_revenue = sum(o['total_sum'] for o in data)

    return f"""
    <html>
        <head>
            <meta charset="UTF-8">
            <title>GBC Analytics Dashboard</title>
            <script src="https://cdn.tailwindcss.com"></script>
            <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        </head>
        <body class="bg-slate-900 text-white font-sans p-10">
            <div class="max-w-6xl mx-auto">
                <header class="mb-10 flex justify-between items-center">
                    <h1 class="text-4xl font-extrabold tracking-tight">GBC Analytics</h1>
                    <div class="bg-indigo-600 px-6 py-3 rounded-lg shadow-lg">
                        <p class="text-sm uppercase opacity-70">Total Revenue</p>
                        <p class="text-2xl font-bold">{total_revenue:,.0f} ₸</p>
                    </div>
                </header>

                <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
                    <div class="bg-slate-800 p-6 rounded-2xl border border-slate-700 shadow-xl">
                        <h2 class="text-xl font-semibold mb-4">Суммы заказов по клиентам</h2>
                        <canvas id="barChart"></canvas>
                    </div>
                    
                    <div class="bg-slate-800 p-6 rounded-2xl border border-slate-700 shadow-xl">
                        <h2 class="text-xl font-semibold mb-4">География (Города)</h2>
                        <canvas id="pieChart"></canvas>
                    </div>
                </div>
            </div>

            <script>
                const data = {data};
                
                // Bar Chart
                new Chart(document.getElementById('barChart'), {{
                    type: 'bar',
                    data: {{
                        labels: data.map(o => o.customer_name),
                        datasets: [{{
                            label: 'Сумма (₸)',
                            data: data.map(o => o.total_sum),
                            backgroundColor: '#6366f1'
                        }}]
                    }},
                    options: {{ plugins: {{ legend: {{ display: false }} }} }}
                }});

                // Pie Chart
                const cities = data.reduce((acc, o) => {{
                    acc[o.city] = (acc[o.city] || 0) + 1;
                    return acc;
                }}, {{}});

                new Chart(document.getElementById('pieChart'), {{
                    type: 'doughnut',
                    data: {{
                        labels: Object.keys(cities),
                        datasets: [{{
                            data: Object.values(cities),
                            backgroundColor: ['#6366f1', '#ec4899', '#f59e0b', '#10b981']
                        }}]
                    }}
                }});
            </script>
        </body>
    </html>
    """