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
(7, 21, 'prerequisite'),   -- Python => ООП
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
(17, 7, 'prerequisite');   -- Структуры данных => Python

INSERT INTO materials (id, title, url, type, language, estimated_hours, checked_at) VALUES
(1, 'Python Official Tutorial', 'https://docs.python.org/3/tutorial/', 'курс', 'en', 10, '2026-12-01'),
(2, 'SQLBolt', 'https://sqlbolt.com/', 'курс', 'en', 5, '2026-12-01'),
(3, 'React Documentation', 'https://react.dev/learn', 'курс', 'en', 8, '2026-12-01');

INSERT INTO material_skills (material_id, skill_id) VALUES
(1, 7),  -- Python
(2, 9),  -- SQL
(3, 5);  -- React

INSERT INTO materials (id, title, url, type, language, estimated_hours, checked_at) VALUES
(1,  'Python Official Tutorial',   'https://docs.python.org/3/tutorial/',                        'курс',    'en', 10, '2026-12-01'),
(2,  'SQLBolt',                    'https://sqlbolt.com/',                                     'курс',    'en', 5,  '2026-12-01'),
(3,  'React Documentation',        'https://react.dev/learn',                                  'курс',    'en', 8,  '2026-12-01'),
(4,  'Django Docs',                'https://docs.djangoproject.com/',                          'курс',    'en', 12, '2026-12-01'),
(5,  'FastAPI Docs',               'https://fastapi.tiangolo.com/',                            'курс',    'en', 6,  '2026-12-01'),
(6,  'PostgreSQL Tutorial',        'https://www.postgresql.org/docs/current/tutorial.html',    'курс',    'en', 7,  '2026-12-01'),
(7,  'Git Book',                   'https://git-scm.com/book/ru/v2',                           'книга',   'ru', 6,  '2026-12-01'),
(8,  'Docker Getting Started',     'https://docs.docker.com/get-started/',                     'курс',    'en', 5,  '2026-12-01'),
(9,  'Linux Journey',              'https://linuxjourney.com/',                                'курс',    'en', 8,  '2026-12-01'),
(10, 'REST API Tutorial',          'https://restfulapi.net/',                                  'статья',  'en', 3,  '2026-12-01');

INSERT INTO material_skills (material_id, skill_id) VALUES
(1, 7),   -- Python
(2, 9),   -- SQL
(3, 5),   -- React
(4, 22),  -- Django
(5, 8),   -- FastAPI
(6, 10),  -- PostgreSQL
(7, 6),   -- Git
(8, 13),  -- Docker
(9, 14),  -- Linux
(10, 15); -- REST API