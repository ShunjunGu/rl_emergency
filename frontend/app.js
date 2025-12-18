// 创建Vue应用
const { createApp } = Vue;

createApp({
    data() {
        return {
            // 物资库存数据
            物资数据: {
                "帐篷": 0,
                "食品": 0,
                "水": 0,
                "医疗用品": 0,
                "救援设备": 0
            },
            // 灾害数据
            灾害数据: {
                "等级": 0,
                "影响范围": 0,
                "受灾人口": 0,
                "持续时间": 0
            },
            // 交通数据
            交通数据: {
                "道路畅通度": 0,
                "平均速度": 0,
                "拥堵路段数": 0
            },
            // 调度方案结果
            调度方案: null,
            // 加载状态
            loading: false
        };
    },
    mounted() {
        // 页面加载时获取模拟数据
        this.获取模拟数据();
    },
    methods: {
        // 获取模拟数据
        async 获取模拟数据() {
            try {
                const response = await fetch('http://localhost:5000/api/模拟数据');
                const data = await response.json();
                
                this.物资数据 = data.物资数据;
                this.灾害数据 = data.灾害数据;
                this.交通数据 = data.交通数据;
            } catch (error) {
                console.error('获取模拟数据失败:', error);
                this.$message.error('获取数据失败，请检查后端服务是否运行');
            }
        },
        // 执行调度
        async 执行调度() {
            this.loading = true;
            this.调度方案 = null;
            
            try {
                const response = await fetch('http://localhost:5000/api/调度', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        物资数据: this.物资数据,
                        灾害数据: this.灾害数据,
                        交通数据: this.交通数据
                    })
                });
                
                const data = await response.json();
                
                if (data.status === 'success') {
                    this.调度方案 = data.调度方案;
                    this.$message.success('调度方案生成成功！');
                } else {
                    this.$message.error('调度方案生成失败');
                }
            } catch (error) {
                console.error('执行调度失败:', error);
                this.$message.error('执行调度失败，请检查后端服务是否运行');
            } finally {
                this.loading = false;
            }
        }
    }
}).use(ElementPlus).mount('#app');
