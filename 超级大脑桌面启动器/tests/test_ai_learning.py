"""
AI学习用户习惯测试用例

测试覆盖：
- 用户行为数据收集
- 操作模式分析
- 偏好学习
- 预测和推荐
- 学习数据持久化
"""

import pytest
import os
import tempfile
import time
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
import sys

# 添加src路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestAILearning:
    """AI学习测试类"""

    def setup_method(self):
        """测试前准备"""
        from src.ai_learning import UserBehaviorAnalyzer, UserPreferenceLearner, BehaviorPredictor
        self.UserBehaviorAnalyzer = UserBehaviorAnalyzer
        self.UserPreferenceLearner = UserPreferenceLearner
        self.BehaviorPredictor = BehaviorPredictor

        # 创建临时目录用于测试数据存储
        self.temp_dir = tempfile.mkdtemp()
        self.data_file = os.path.join(self.temp_dir, "user_behavior.json")

    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    @pytest.mark.unit
    def test_behavior_analyzer_initialization(self):
        """测试行为分析器初始化"""
        analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)

        assert analyzer.user_id == "test_user"
        assert analyzer.data_file == self.data_file
        assert isinstance(analyzer.behaviors, list)
        assert isinstance(analyzer.patterns, dict)

    @pytest.mark.unit
    def test_record_user_behavior(self):
        """测试记录用户行为"""
        analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)

        # 记录行为
        behavior_data = {
            "action": "file_open",
            "resource": "/home/user/document.txt",
            "timestamp": time.time(),
            "duration": 120,
            "success": True
        }

        analyzer.record_behavior(**behavior_data)

        assert len(analyzer.behaviors) == 1
        recorded = analyzer.behaviors[0]
        assert recorded["action"] == "file_open"
        assert recorded["resource"] == "/home/user/document.txt"
        assert recorded["duration"] == 120

    @pytest.mark.unit
    def test_analyze_behavior_patterns(self):
        """测试行为模式分析"""
        analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)

        # 添加多个行为记录
        base_time = time.time()
        behaviors = [
            {"action": "file_open", "resource": "document.txt", "timestamp": base_time, "hour": 9},
            {"action": "file_open", "resource": "spreadsheet.xlsx", "timestamp": base_time + 3600, "hour": 10},
            {"action": "file_open", "resource": "presentation.pptx", "timestamp": base_time + 7200, "hour": 11},
            {"action": "file_open", "resource": "document.txt", "timestamp": base_time + 86400, "hour": 9},  # 次日
        ]

        for behavior in behaviors:
            analyzer.record_behavior(**behavior)

        # 分析模式
        patterns = analyzer.analyze_patterns()

        assert "daily_patterns" in patterns
        assert "preferred_times" in patterns
        assert "frequent_actions" in patterns
        assert "resource_preferences" in patterns

        # 检查文件类型偏好
        assert ".txt" in patterns["resource_preferences"]
        assert patterns["resource_preferences"][".txt"] == 2

    @pytest.mark.unit
    def test_preference_learner_initialization(self):
        """测试偏好学习器初始化"""
        learner = self.UserPreferenceLearner(user_id="test_user", data_file=self.data_file)

        assert learner.user_id == "test_user"
        assert isinstance(learner.preferences, dict)
        assert isinstance(learner.feedback_history, list)

    @pytest.mark.unit
    def test_learn_user_preferences(self):
        """测试学习用户偏好"""
        learner = self.UserPreferenceLearner(user_id="test_user", data_file=self.data_file)

        # 模拟用户反馈
        feedbacks = [
            {"action": "file_organize", "result": "accepted", "score": 0.8},
            {"action": "file_organize", "result": "accepted", "score": 0.9},
            {"action": "file_backup", "result": "rejected", "score": 0.2},
            {"action": "file_cleanup", "result": "accepted", "score": 0.7}
        ]

        for feedback in feedbacks:
            learner.record_feedback(**feedback)

        # 学习偏好
        preferences = learner.learn_preferences()

        assert "file_organize" in preferences
        assert "file_backup" in preferences
        assert "file_cleanup" in preferences

        # file_organize 应该有更高的偏好分数
        assert preferences["file_organize"] > preferences["file_backup"]

    @pytest.mark.unit
    def test_behavior_predictor(self):
        """测试行为预测器"""
        predictor = self.BehaviorPredictor(user_id="test_user", data_file=self.data_file)

        # 添加历史行为
        history = [
            {"action": "file_open", "resource": "work_doc.txt", "hour": 9, "weekday": 0},
            {"action": "file_open", "resource": "work_doc.txt", "hour": 9, "weekday": 1},
            {"action": "file_open", "resource": "work_doc.txt", "hour": 10, "weekday": 2},
            {"action": "file_save", "resource": "work_doc.txt", "hour": 11, "weekday": 0},
        ]

        for behavior in history:
            predictor.add_historical_behavior(**behavior)

        # 预测下一次行为
        current_time = time.time()
        predictions = predictor.predict_next_actions(current_time)

        assert isinstance(predictions, list)
        assert len(predictions) > 0

        # 检查预测结果结构
        prediction = predictions[0]
        assert "action" in prediction
        assert "confidence" in prediction
        assert "expected_time" in prediction

    @pytest.mark.unit
    def test_personalized_recommendations(self):
        """测试个性化推荐"""
        analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)
        predictor = self.BehaviorPredictor(user_id="test_user", data_file=self.data_file)

        # 添加行为数据
        behaviors = [
            {"action": "file_backup", "resource": "/home/user/docs", "timestamp": time.time() - 3600},
            {"action": "file_cleanup", "resource": "/tmp", "timestamp": time.time() - 1800},
            {"action": "file_organize", "resource": "/home/user/downloads", "timestamp": time.time() - 900},
        ]

        for behavior in behaviors:
            analyzer.record_behavior(**behavior)

        # 生成推荐
        recommendations = predictor.generate_recommendations(analyzer)

        assert isinstance(recommendations, list)
        assert len(recommendations) > 0

        # 检查推荐结构
        rec = recommendations[0]
        assert "action" in rec
        assert "reason" in rec
        assert "confidence" in rec

    @pytest.mark.unit
    def test_data_persistence(self):
        """测试数据持久化"""
        analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)

        # 添加行为数据
        analyzer.record_behavior("file_open", "test.txt", time.time(), 60, True)
        analyzer.record_behavior("file_save", "test.txt", time.time() + 60, 30, True)

        # 保存数据
        analyzer.save_data()

        # 创建新的分析器实例
        new_analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)

        # 验证数据是否正确加载
        assert len(new_analyzer.behaviors) == 2
        assert new_analyzer.behaviors[0]["action"] == "file_open"
        assert new_analyzer.behaviors[1]["action"] == "file_save"

    @pytest.mark.unit
    def test_privacy_protection(self):
        """测试隐私保护"""
        analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)

        # 添加包含敏感信息的记录
        sensitive_data = {
            "action": "file_access",
            "resource": "/home/user/private/financial_data.xlsx",
            "timestamp": time.time(),
            "contains_sensitive": True
        }

        analyzer.record_behavior(**sensitive_data)

        # 验证敏感数据是否被适当处理（脱敏）
        behavior = analyzer.behaviors[0]
        assert "private" not in behavior.get("resource", "")
        assert behavior.get("privacy_level", "public") == "sensitive"

    @pytest.mark.unit
    def test_learning_adaptation(self):
        """测试学习适应性"""
        learner = self.UserPreferenceLearner(user_id="test_user", data_file=self.data_file)

        # 初始偏好
        initial_prefs = learner.learn_preferences()
        assert len(initial_prefs) == 0

        # 添加反馈并重新学习
        learner.record_feedback("file_organize", "accepted", 0.8)
        learner.record_feedback("file_backup", "accepted", 0.9)
        learner.record_feedback("file_organize", "accepted", 0.7)

        updated_prefs = learner.learn_preferences()

        assert len(updated_prefs) == 2
        assert "file_organize" in updated_prefs
        assert "file_backup" in updated_prefs
        assert updated_prefs["file_backup"] > updated_prefs["file_organize"]  # backup 有更高分数

    @pytest.mark.unit
    def test_context_aware_predictions(self):
        """测试上下文感知预测"""
        predictor = self.BehaviorPredictor(user_id="test_user", data_file=self.data_file)

        # 添加上下文相关的历史行为
        behaviors = [
            {"action": "file_open", "resource": "work.txt", "hour": 9, "weekday": 0, "context": "work"},
            {"action": "file_open", "resource": "game.exe", "hour": 20, "weekday": 5, "context": "leisure"},
            {"action": "file_open", "resource": "work.txt", "hour": 9, "weekday": 1, "context": "work"},
        ]

        for behavior in behaviors:
            predictor.add_historical_behavior(**behavior)

        # 在工作时间进行预测
        work_time = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
        work_predictions = predictor.predict_next_actions(work_time.timestamp(), context="work")

        # 在休闲时间进行预测
        leisure_time = datetime.now().replace(hour=20, minute=0, second=0, microsecond=0)
        leisure_predictions = predictor.predict_next_actions(leisure_time.timestamp(), context="leisure")

        assert len(work_predictions) > 0
        assert len(leisure_predictions) > 0

        # 工作时间应该更可能预测打开工作文件
        work_actions = [p["action"] for p in work_predictions]
        assert "file_open" in work_actions

    @pytest.mark.unit
    def test_performance_monitoring(self):
        """测试性能监控"""
        analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)

        # 记录大量行为
        for i in range(100):
            analyzer.record_behavior(f"action_{i}", f"resource_{i}", time.time() + i, 1, True)

        # 分析性能
        start_time = time.time()
        patterns = analyzer.analyze_patterns()
        analysis_time = time.time() - start_time

        # 分析应该在合理时间内完成
        assert analysis_time < 5.0  # 5秒内完成
        assert len(patterns) > 0

    @pytest.mark.unit
    def test_error_handling_in_learning(self):
        """测试学习过程中的错误处理"""
        analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)

        # 添加无效数据
        analyzer.record_behavior("", "", None, -1, "invalid")  # 无效数据

        # 添加正常数据
        analyzer.record_behavior("file_open", "test.txt", time.time(), 60, True)

        # 分析应该能处理无效数据而不崩溃
        patterns = analyzer.analyze_patterns()
        assert isinstance(patterns, dict)
        assert len(analyzer.behaviors) == 2  # 包含无效数据

    @pytest.mark.unit
    def test_data_cleanup_and_maintenance(self):
        """测试数据清理和维护"""
        analyzer = self.UserBehaviorAnalyzer(user_id="test_user", data_file=self.data_file)

        # 添加过期数据
        old_time = time.time() - (365 * 24 * 60 * 60)  # 1年前
        analyzer.record_behavior("old_action", "old_resource", old_time, 60, True)

        # 添加新数据
        new_time = time.time()
        analyzer.record_behavior("new_action", "new_resource", new_time, 60, True)

        # 清理过期数据
        analyzer.cleanup_old_data(max_age_days=30)

        # 应该只保留新数据
        assert len(analyzer.behaviors) == 1
        assert analyzer.behaviors[0]["action"] == "new_action"