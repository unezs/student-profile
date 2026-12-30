-- 1. Специальности
INSERT INTO specialties (id, code, name) VALUES
(1, 'frontend', 'Frontend-разработчик'),
(2, 'python-backend', 'Python backend-разработчик'),
(3, 'data-analyst', 'Аналитик данных');

-- 2. Навыки (30 штук)
INSERT INTO skills (id, name) VALUES
(1,'HTML'),(2,'CSS'),(3,'JavaScript'),(4,'TypeScript'),(5,'React'),
(6,'Git'),(7,'Python'),(8,'FastAPI'),(9,'SQL'),(10,'PostgreSQL'),
(11,'Pandas'),(12,'NumPy'),(13,'Docker'),(14,'Linux'),(15,'REST API'),
(16,'Алгоритмы'),(17,'Структуры данных'),(18,'Тестирование'),
(19,'Статистика'),(20,'Визуализация данных'),
(21,'ООП'),(22,'Django'),(23,'Node.js'),(24,'Vue.js'),
(25,'Веб-вёрстка'),(26,'Асинхронность'),(27,'Jupyter'),
(28,'Математическая статистика'),(29,'ETL'),(30,'Airflow');

-- 3. Требования: Frontend (specialty_id = 1)
INSERT INTO requirements (specialty_id, skill_id, required_level, priority) VALUES
(1, 1, 2, 2),  -- HTML
(1, 2, 2, 2),  -- CSS
(1, 3, 2, 3),  -- JavaScript
(1, 4, 2, 2),  -- TypeScript
(1, 5, 2, 3),  -- React
(1, 6, 2, 1),  -- Git
(1, 15, 2, 2), -- REST API
(1, 18, 1, 1), -- Тестирование
(1, 25, 2, 1); -- Веб-вёрстка

-- 4. Требования: Python backend (specialty_id = 2)
INSERT INTO requirements (specialty_id, skill_id, required_level, priority) VALUES
(2, 7, 3, 3),   -- Python
(2, 8, 2, 3),   -- FastAPI
(2, 9, 2, 3),   -- SQL
(2, 10, 2, 2),  -- PostgreSQL
(2, 6, 2, 1),   -- Git
(2, 13, 1, 1),  -- Docker
(2, 14, 1, 1),  -- Linux
(2, 15, 2, 2),  -- REST API
(2, 16, 2, 2),  -- Алгоритмы
(2, 17, 2, 2),  -- Структуры данных
(2, 21, 2, 2),  -- ООП
(2, 22, 2, 2),  -- Django
(2, 26, 2, 2),  -- Асинхронность
(2, 18, 1, 1);  -- Тестирование

-- 5. Требования: Аналитик данных (specialty_id = 3)
INSERT INTO requirements (specialty_id, skill_id, required_level, priority) VALUES
(3, 7, 2, 2),   -- Python
(3, 9, 3, 3),   -- SQL
(3, 10, 2, 2),  -- PostgreSQL
(3, 11, 3, 3),  -- Pandas
(3, 12, 2, 2),  -- NumPy
(3, 19, 2, 3),  -- Статистика
(3, 20, 2, 3),  -- Визуализация данных
(3, 27, 2, 1),  -- Jupyter
(3, 28, 2, 2),  -- Математическая статистика
(3, 29, 2, 2),  -- ETL
(3, 30, 1, 1);  -- Airflow

-- 6. Предпосылки (source => target)
INSERT INTO prerequisites (source_skill_id, target_skill_id, type) VALUES
(1, 25, 'prerequisite'),   -- HTML => Веб-вёрстка
(2, 25, 'prerequisite'),   -- CSS => Веб-вёрстка
(3, 4, 'prerequisite'),    -- JavaScript => TypeScript
(3, 5, 'prerequisite'),    -- JavaScript => React
(3, 23, 'prerequisite'),   -- JavaScript => Node.js
(3, 24, 'prerequisite'),   -- JavaScript => Vue.js
(4, 5, 'prerequisite'),    -- TypeScript => React

(7, 8, 'prerequisite'),    -- Python => FastAPI
(7, 22, 'prerequisite'),   -- Python => Django
(7, 11, 'prerequisite'),   -- Python => Pandas
(7, 12, 'prerequisite'),   -- Python => NumPy
(7, 26, 'prerequisite'),   -- Python => Асинхронность
(21, 8, 'prerequisite'),   -- ООП => FastAPI
(21, 22, 'prerequisite'),  -- ООП => Django
(9, 10, 'prerequisite'),   -- SQL => PostgreSQL
(9, 29, 'prerequisite'),   -- SQL => ETL
(11, 29, 'prerequisite'),  -- Pandas => ETL
(19, 28, 'prerequisite'),  -- Статистика => Математическая статистика
(12, 11, 'prerequisite'),  -- NumPy => Pandas
(16, 17, 'prerequisite'),  -- Алгоритмы => Структуры данных
(1, 5, 'prerequisite');

INSERT INTO skills (id,name) VALUES
(31, 'Java'),
(32, 'Spring Boot'),
(33, 'CI/CD'),
(34, 'Kubernetes'),
(35, 'BPMN'),
(36, 'UML'),
(37, 'Тест-дизайн'),
(38, 'Selenium'),
(39, 'Машинное обучение'),
(40, 'scikit-learn'),
(41, 'PyTorch'),
(42, 'Линейная алгебра'),
(43, 'MLOps'),
(44, 'Требования'),
(45, 'HTTP'),
(46, 'Terraform');

INSERT INTO specialties (id,code,name) VALUES
(4, 'java-backend', 'Java backend-разработчик'),
(5, 'fullstack', 'Fullstack-разработчик'),
(6, 'system-analyst', 'Системный аналитик'),
(7, 'data-scientist', 'Data Scientist'),
(8, 'devops', 'DevOps-инженер'),
(9, 'qa', 'QA-инженер'),
(10, 'ml', 'ML-инженер');

INSERT INTO requirements (specialty_id,skill_id,required_level,priority) VALUES
(4, 31, 3, 3),
(4, 32, 2, 3),
(4, 21, 2, 3),
(4, 9, 2, 2),
(4, 10, 2, 2),
(4, 15, 2, 2),
(4, 6, 1, 1),
(4, 18, 1, 1),
(4, 13, 1, 1),
(4, 17, 1, 1),
(5, 3, 3, 3),
(5, 5, 2, 3),
(5, 23, 2, 3),
(5, 1, 2, 2),
(5, 2, 2, 2),
(5, 4, 2, 2),
(5, 6, 1, 1),
(5, 9, 1, 1),
(5, 15, 1, 1),
(5, 18, 1, 1),
(6, 44, 3, 3),
(6, 35, 2, 3),
(6, 36, 2, 3),
(6, 9, 2, 2),
(6, 15, 2, 2),
(6, 45, 2, 2),
(6, 20, 1, 1),
(7, 7, 3, 3),
(7, 39, 2, 3),
(7, 19, 2, 3),
(7, 11, 2, 2),
(7, 12, 2, 2),
(7, 28, 2, 2),
(7, 40, 1, 1),
(7, 42, 1, 1),
(7, 20, 1, 1),
(7, 27, 1, 1),
(7, 9, 1, 1),
(8, 14, 3, 3),
(8, 13, 2, 3),
(8, 33, 2, 3),
(8, 34, 2, 2),
(8, 46, 2, 2),
(8, 6, 2, 2),
(8, 7, 1, 1),
(8, 45, 1, 1),
(9, 18, 3, 3),
(9, 37, 2, 3),
(9, 38, 2, 3),
(9, 9, 2, 2),
(9, 15, 2, 2),
(9, 45, 2, 2),
(9, 6, 1, 1),
(9, 7, 1, 1),
(10, 7, 3, 3),
(10, 39, 2, 3),
(10, 41, 2, 3),
(10, 40, 2, 2),
(10, 42, 2, 2),
(10, 12, 2, 2),
(10, 19, 1, 1),
(10, 43, 1, 1),
(10, 13, 1, 1),
(10, 6, 1, 1),
(10, 15, 1, 1),
(10, 11, 1, 1);

INSERT INTO prerequisites (source_skill_id,target_skill_id,type) VALUES
(31, 32, 'prerequisite'),
(21, 32, 'prerequisite'),
(6, 33, 'prerequisite'),
(13, 34, 'prerequisite'),
(14, 13, 'prerequisite'),
(44, 35, 'prerequisite'),
(44, 36, 'prerequisite'),
(18, 37, 'prerequisite'),
(18, 38, 'prerequisite'),
(19, 39, 'prerequisite'),
(42, 39, 'prerequisite'),
(7, 39, 'prerequisite'),
(39, 40, 'prerequisite'),
(39, 41, 'prerequisite'),
(39, 43, 'prerequisite'),
(13, 43, 'prerequisite'),
(45, 15, 'prerequisite'),
(7, 27, 'prerequisite'),
(29, 30, 'prerequisite'),
(14, 46, 'prerequisite');

INSERT INTO materials (id,title,url,type,language,checked_at) VALUES
(1, 'The Python Tutorial', 'https://docs.python.org/3/tutorial/', 'материал', 'en', '2026-12-30'),
(2, 'SQLBolt', 'https://sqlbolt.com/', 'материал', 'en', '2026-12-30'),
(3, 'React · Quick Start', 'https://react.dev/learn', 'материал', 'en', '2026-12-30'),
(4, 'Django · Первое приложение', 'https://docs.djangoproject.com/en/stable/intro/tutorial01/', 'материал', 'en', '2026-12-30'),
(5, 'FastAPI · Руководство', 'https://fastapi.tiangolo.com/ru/tutorial/', 'материал', 'ru', '2026-12-30'),
(6, 'PostgreSQL Tutorial', 'https://www.postgresql.org/docs/current/tutorial.html', 'материал', 'en', '2026-12-30'),
(7, 'Pro Git', 'https://git-scm.com/book/ru/v2', 'материал', 'ru', '2026-12-30'),
(8, 'Docker · Get started', 'https://docs.docker.com/get-started/', 'материал', 'en', '2026-12-30'),
(9, 'Linux · Ubuntu', 'https://ubuntu.com/tutorials/command-line-for-beginners', 'материал', 'en', '2026-12-30'),
(10, 'REST API Tutorial', 'https://restfulapi.net/', 'материал', 'en', '2026-12-30'),
(11, 'HTML · MDN', 'https://developer.mozilla.org/ru/docs/Web/HTML', 'материал', 'ru', '2026-12-30'),
(12, 'CSS · MDN', 'https://developer.mozilla.org/ru/docs/Web/CSS', 'материал', 'ru', '2026-12-30'),
(13, 'Современный учебник JavaScript', 'https://learn.javascript.ru/', 'материал', 'ru', '2026-12-30'),
(14, 'TypeScript Handbook', 'https://www.typescriptlang.org/docs/handbook/intro.html', 'материал', 'en', '2026-12-30'),
(15, '10 minutes to pandas', 'https://pandas.pydata.org/docs/user_guide/10min.html', 'материал', 'en', '2026-12-30'),
(16, 'NumPy for beginners', 'https://numpy.org/doc/stable/user/absolute_beginners.html', 'материал', 'en', '2026-12-30'),
(17, 'Алгоритмы · Яндекс', 'https://education.yandex.ru/handbook/algorithms', 'материал', 'ru', '2026-12-30'),
(18, 'Структуры данных Python', 'https://docs.python.org/3/tutorial/datastructures.html', 'материал', 'en', '2026-12-30'),
(19, 'ISTQB · Foundation Level', 'https://www.istqb.org/certifications/certified-tester-foundation-level', 'материал', 'en', '2026-12-30'),
(20, 'Статистика · OpenStax', 'https://openstax.org/details/books/introductory-statistics-2e', 'материал', 'en', '2026-12-30'),
(21, 'Matplotlib · Quick start', 'https://matplotlib.org/stable/users/explain/quick_start.html', 'материал', 'en', '2026-12-30'),
(22, 'Объекты и классы', 'https://dev.java/learn/classes-objects/', 'материал', 'en', '2026-12-30'),
(23, 'Introduction to Node.js', 'https://nodejs.org/en/learn/getting-started/introduction-to-nodejs', 'материал', 'en', '2026-12-30'),
(24, 'Vue · Руководство', 'https://vuejs.org/guide/introduction.html', 'материал', 'en', '2026-12-30'),
(25, 'CSS Layout', 'https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout', 'материал', 'en', '2026-12-30'),
(26, 'asyncio', 'https://docs.python.org/3/library/asyncio.html', 'материал', 'en', '2026-12-30'),
(27, 'Jupyter · Try', 'https://jupyter.org/try', 'материал', 'en', '2026-12-30'),
(28, 'Statistics and probability', 'https://www.khanacademy.org/math/statistics-probability', 'материал', 'en', '2026-12-30'),
(29, 'Что такое ETL', 'https://aws.amazon.com/what-is/etl/', 'материал', 'en', '2026-12-30'),
(30, 'Airflow · Tutorial', 'https://airflow.apache.org/docs/apache-airflow/stable/tutorial/index.html', 'материал', 'en', '2026-12-30'),
(31, 'Java · Learn', 'https://dev.java/learn/', 'материал', 'en', '2026-12-30'),
(32, 'Spring Boot · Первое приложение', 'https://spring.io/guides/gs/spring-boot', 'материал', 'en', '2026-12-30'),
(33, 'GitHub Actions', 'https://docs.github.com/en/actions', 'материал', 'en', '2026-12-30'),
(34, 'Kubernetes · Basics', 'https://kubernetes.io/docs/tutorials/kubernetes-basics/', 'материал', 'en', '2026-12-30'),
(35, 'BPMN · Examples', 'https://camunda.com/bpmn/examples/', 'материал', 'en', '2026-12-30'),
(36, 'UML · Диаграммы', 'https://plantuml.com/ru/', 'материал', 'ru', '2026-12-30'),
(37, 'Техники тестирования · ISTQB', 'https://www.istqb.org/certifications/certified-tester-foundation-level', 'материал', 'en', '2026-12-30'),
(38, 'Selenium · WebDriver', 'https://www.selenium.dev/documentation/webdriver/', 'материал', 'en', '2026-12-30'),
(39, 'Machine Learning Crash Course', 'https://developers.google.com/machine-learning/crash-course', 'материал', 'en', '2026-12-30'),
(40, 'scikit-learn · Getting Started', 'https://scikit-learn.org/stable/getting_started.html', 'материал', 'en', '2026-12-30'),
(41, 'PyTorch · Learn the Basics', 'https://docs.pytorch.org/tutorials/beginner/basics/intro.html', 'материал', 'en', '2026-12-30'),
(42, 'Linear Algebra · MIT', 'https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/', 'материал', 'en', '2026-12-30'),
(43, 'MLflow · Getting Started', 'https://mlflow.org/docs/latest/ml/', 'материал', 'en', '2026-12-30'),
(44, 'Requirements Engineering · IREB', 'https://www.ireb.org/', 'материал', 'en', '2026-12-30'),
(45, 'HTTP · MDN', 'https://developer.mozilla.org/ru/docs/Web/HTTP', 'материал', 'ru', '2026-12-30'),
(46, 'Terraform · Tutorials', 'https://developer.hashicorp.com/terraform/tutorials', 'материал', 'en', '2026-12-30');

INSERT INTO material_skills (material_id,skill_id) VALUES
(1, 7),
(2, 9),
(3, 5),
(4, 22),
(5, 8),
(6, 10),
(7, 6),
(8, 13),
(9, 14),
(10, 15),
(11, 1),
(12, 2),
(13, 3),
(14, 4),
(15, 11),
(16, 12),
(17, 16),
(18, 17),
(19, 18),
(20, 19),
(21, 20),
(22, 21),
(23, 23),
(24, 24),
(25, 25),
(26, 26),
(27, 27),
(28, 28),
(29, 29),
(30, 30),
(31, 31),
(32, 32),
(33, 33),
(34, 34),
(35, 35),
(36, 36),
(37, 37),
(38, 38),
(39, 39),
(40, 40),
(41, 41),
(42, 42),
(43, 43),
(44, 44),
(45, 45),
(46, 46);

-- Microsoft Learn Catalog API, duration_in_minutes converted to hours
INSERT INTO materials (id,title,url,type,language,estimated_hours,checked_at) VALUES
(47, 'Introduction to DevOps principles for machine learning', 'https://learn.microsoft.com/en-us/training/modules/introduction-development-operations-principles-for-machine-learn/', 'курс', 'en', 33/60.0, '2026-12-30'),
(48, 'Introduction to Git', 'https://learn.microsoft.com/en-us/training/modules/intro-to-git/', 'курс', 'en', 86/60.0, '2026-12-30'),
(49, 'Introduction to machine learning concepts', 'https://learn.microsoft.com/en-us/training/modules/fundamentals-machine-learning/', 'курс', 'en', 93/60.0, '2026-12-30'),
(50, 'Introduction to infrastructure as code using Terraform', 'https://learn.microsoft.com/en-us/training/modules/terraform-introduction-to-infrastructure-as-code/', 'курс', 'en', 28/60.0, '2026-12-30'),
(51, 'Introduction to Transact-SQL', 'https://learn.microsoft.com/en-us/training/modules/introduction-to-transact-sql/', 'курс', 'en', 61/60.0, '2026-12-30'),
(52, 'Introduction to GitHub Actions', 'https://learn.microsoft.com/en-us/training/modules/introduction-to-github-actions/', 'курс', 'en', 30/60.0, '2026-12-30');

INSERT INTO material_skills (material_id,skill_id) VALUES
(47,43),(48,6),(49,39),(50,46),(51,9),(52,33);
