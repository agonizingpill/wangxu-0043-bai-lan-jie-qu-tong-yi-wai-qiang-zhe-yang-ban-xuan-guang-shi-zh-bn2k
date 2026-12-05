# 白栏 · 街区统一外墙遮阳板眩光试装

枫行街更新组为底层店与三层工作间同时选一套遮阳板角。过去只看附近试件平均照度，街口最强时段会漏测。主入口门扇开启空间和眼平测试也分在两个巡查表里。白栏把同向实验数据和实际楼层试装绑到单一板角的签批。

```sh
cp .env.example .env
docker compose up -d --build --wait
docker compose exec -T backend python -m scripts.seed_demo
curl http://127.0.0.1:18622/health
```

网关、API、数据库端口为 18622、19622、18122。向 `POST /auth/login` 发送用户名口令后使用 Bearer token，接口详见 `GET /openapi.json`。主管 `admin/admin-wangxu-demo` 登测区和实验曲线并批准，场务 `operator/operator-wangxu-demo` 提方案、录实际试光，阅读账号 `viewer/viewer-wangxu-demo` 核查数据。

1. 08:30 登记 `BUILD-M13` 的 1 层西向和 3 层东向，首层门洞可保留投影 34 cm。
2. 试 50 cm 板斜 60° 会占门扇轨迹，方案拒绝。提交 30° 时投影 25 cm，可进入试装。
3. worker 分别拟合东、西向高分位照度，并对强光设计工况输出各层 Q90 预测。
4. 11:40 在接近设计光线的条件下量首层窗面 798 lux，三层窗面 880 lux。背光过暗或板角不同的实测不会算数。
5. 实际开门眼平回测不得缺。第一次实际只开 87°，低于 95° 设计限制，试装停留。另一候选实测开 103°，入口 710 lux。
6. 核准通过的共同角度，附现场入口测量编号，楼层实测和 Q90 风险共同满足后签 30°。

回归使用标定的入射照度、太阳高度角、板角，分窗向标准化后拟合 0.90 分位，训练范围外拒绝外推。几何初筛取板长乘从墙面转角的正弦。最终批准仍复核实际门扇和各层灯表。模拟阈值仅用于项目演示。

Python 3.11/FastAPI、PostgreSQL、Redis、worker、Nginx 五服务。源在 `backend/domain`，数据库定义在 `backend/migrations`，种子在 `backend/scripts/seed_demo.py`。窗向、平面、试装态见 `facade_catalog.py`、`actual_mockup.py` 及业务迁移，角色见登录种子和路由依赖。可本地安装 `backend/requirements.txt`、等数据存储可达并设置 JWT 后，在 `backend` 启动 `uvicorn main:app` 和 `python -m core.queue_worker`。许可证见 [LICENSE](LICENSE)。
