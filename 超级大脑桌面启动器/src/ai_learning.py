"""
AI学习用户习惯模块

提供智能学习用户行为模式和偏好的功能：
- 用户行为数据收集和分析
- 操作模式识别
- 偏好学习和适应
- 行为预测和推荐
- 个性化用户体验
"""

import os
import json
import time
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from collections import defaultdict, Counter
import statistics
from pathlib import Path

from .logging_config import main_logger
from .audit_logger import audit_logger, AuditEvent, AuditEventType


class UserBehavior:
    """用户行为记录"""

    def __init__(self,
                 action: str,
                 resource: str,
                 timestamp: float,
                 duration: Optional[float] = None,
                 success: bool = True,
                 metadata: Optional[Dict[str, Any]] = None):
        """
        初始化用户行为

        Args:
            action: 行为动作
            resource: 操作资源
            timestamp: 时间戳
            duration: 持续时间（秒）
            success: 是否成功
            metadata: 额外元数据
        """
        self.action = action
        self.resource = resource
        self.timestamp = timestamp
        self.duration = duration
        self.success = success
        self.metadata = metadata or {}

        # 提取时间特征
        dt = datetime.fromtimestamp(timestamp)
        self.hour = dt.hour
        self.weekday = dt.weekday()  # 0=Monday, 6=Sunday
        self.month = dt.month
        self.day_of_month = dt.day

        # 计算行为哈希（用于去重）
        self.hash = self._calculate_hash()

    def _calculate_hash(self) -> str:
        """计算行为哈希"""
        data = f"{self.action}:{self.resource}:{int(self.timestamp)}"
        return hashlib.md5(data.encode()).hexdigest()[:16]

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "action": self.action,
            "resource": self.resource,
            "timestamp": self.timestamp,
            "duration": self.duration,
            "success": self.success,
            "metadata": self.metadata,
            "hour": self.hour,
            "weekday": self.weekday,
            "month": self.month,
            "day_of_month": self.day_of_month,
            "hash": self.hash
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UserBehavior':
        """从字典创建行为对象"""
        behavior = cls(
            action=data["action"],
            resource=data["resource"],
            timestamp=data["timestamp"],
            duration=data.get("duration"),
            success=data.get("success", True),
            metadata=data.get("metadata", {})
        )
        behavior.hash = data.get("hash", behavior._calculate_hash())
        return behavior


class UserBehaviorAnalyzer:
    """用户行为分析器"""

    def __init__(self, user_id: str, data_file: Optional[str] = None, max_behaviors: int = 10000):
        """
        初始化行为分析器

        Args:
            user_id: 用户ID
            data_file: 数据文件路径
            max_behaviors: 最大行为记录数量
        """
        self.user_id = user_id
        self.max_behaviors = max_behaviors
        self.behaviors: List[UserBehavior] = []
        self.patterns: Dict[str, Any] = {}

        # 数据文件路径
        if data_file is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "learning")
            os.makedirs(data_dir, exist_ok=True)
            data_file = os.path.join(data_dir, f"{user_id}_behavior.json")

        self.data_file = data_file

        # 加载历史数据
        self._load_data()

        main_logger.info(f"用户行为分析器初始化完成: {user_id}")

    def record_behavior(self, action: str, resource: str, timestamp: Optional[float] = None,
                       duration: Optional[float] = None, success: bool = True,
                       metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        记录用户行为

        Args:
            action: 行为动作
            resource: 操作资源
            timestamp: 时间戳
            duration: 持续时间
            success: 是否成功
            metadata: 额外元数据
        """
        behavior = UserBehavior(
            action=action,
            resource=resource,
            timestamp=timestamp or time.time(),
            duration=duration,
            success=success,
            metadata=metadata or {}
        )

        # 检查是否重复（基于哈希）
        if not any(b.hash == behavior.hash for b in self.behaviors[-100:]):  # 只检查最近100条
            self.behaviors.append(behavior)

            # 限制行为记录数量
            if len(self.behaviors) > self.max_behaviors:
                self.behaviors = self.behaviors[-self.max_behaviors:]

            # 记录审计事件
            audit_logger.log_event(AuditEvent(
                event_type=AuditEventType.USER_LOGIN,  # 这里应该用更合适的事件类型
                user_id=self.user_id,
                resource=resource,
                action=action,
                status="success" if success else "failed",
                details={
                    "duration": duration,
                    "metadata_keys": list(metadata.keys()) if metadata else []
                }
            ))

            main_logger.debug(f"用户行为已记录: {action} on {resource}")

    def analyze_patterns(self) -> Dict[str, Any]:
        """
        分析行为模式

        Returns:
            分析结果字典
        """
        if len(self.behaviors) < 10:
            return {"insufficient_data": True, "min_required": 10}

        patterns = {
            "total_behaviors": len(self.behaviors),
            "time_range": {
                "start": min(b.timestamp for b in self.behaviors),
                "end": max(b.timestamp for b in self.behaviors)
            },
            "action_distribution": {},
            "resource_types": {},
            "time_patterns": {},
            "success_rate": {},
            "daily_patterns": {},
            "weekly_patterns": {},
            "preferred_times": {},
            "frequent_actions": [],
            "resource_preferences": {}
        }

        # 分析动作分布
        actions = Counter(b.action for b in self.behaviors)
        patterns["action_distribution"] = dict(actions.most_common(10))

        # 分析成功率
        for action in actions.keys():
            action_behaviors = [b for b in self.behaviors if b.action == action]
            success_rate = sum(1 for b in action_behaviors if b.success) / len(action_behaviors)
            patterns["success_rate"][action] = round(success_rate, 2)

        # 分析时间模式
        hour_counts = Counter(b.hour for b in self.behaviors)
        patterns["preferred_times"] = dict(hour_counts.most_common(5))

        weekday_counts = Counter(b.weekday for b in self.behaviors)
        patterns["weekly_patterns"] = dict(weekday_counts.most_common())

        # 分析资源类型偏好
        resource_extensions = Counter()
        for behavior in self.behaviors:
            if '.' in behavior.resource:
                ext = Path(behavior.resource).suffix.lower()
                resource_extensions[ext] += 1

        patterns["resource_preferences"] = dict(resource_extensions.most_common(10))

        # 分析每日模式
        daily_actions = defaultdict(list)
        for behavior in self.behaviors:
            day_key = datetime.fromtimestamp(behavior.timestamp).date().isoformat()
            daily_actions[day_key].append(behavior.action)

        # 计算平均每日动作数
        daily_counts = [len(actions) for actions in daily_actions.values()]
        if daily_counts:
            patterns["daily_patterns"] = {
                "average_actions_per_day": round(statistics.mean(daily_counts), 1),
                "max_actions_per_day": max(daily_counts),
                "min_actions_per_day": min(daily_counts)
            }

        # 找出频繁动作序列
        action_sequences = []
        sorted_behaviors = sorted(self.behaviors, key=lambda b: b.timestamp)

        for i in range(len(sorted_behaviors) - 1):
            current = sorted_behaviors[i]
            next_action = sorted_behaviors[i + 1]

            # 如果两个动作间隔小于5分钟，认为是序列
            if next_action.timestamp - current.timestamp < 300:
                action_sequences.append((current.action, next_action.action))

        sequence_counts = Counter(action_sequences)
        patterns["frequent_action_sequences"] = dict(sequence_counts.most_common(5))

        # 存储分析结果
        self.patterns = patterns
        self._save_data()

        main_logger.info(f"用户行为模式分析完成: {len(self.behaviors)} 条记录")
        return patterns

    def get_similar_behaviors(self, current_behavior: UserBehavior,
                            limit: int = 5) -> List[UserBehavior]:
        """
        查找相似行为

        Args:
            current_behavior: 当前行为
            limit: 返回数量限制

        Returns:
            相似行为列表
        """
        similarities = []

        for behavior in self.behaviors[-1000:]:  # 只检查最近1000条
            if behavior.hash == current_behavior.hash:
                continue

            similarity_score = self._calculate_similarity(current_behavior, behavior)
            similarities.append((behavior, similarity_score))

        # 按相似度排序
        similarities.sort(key=lambda x: x[1], reverse=True)

        return [behavior for behavior, score in similarities[:limit]]

    def _calculate_similarity(self, behavior1: UserBehavior, behavior2: UserBehavior) -> float:
        """计算两个行为的相似度"""
        score = 0.0

        # 动作相同 +0.4
        if behavior1.action == behavior2.action:
            score += 0.4

        # 资源类型相似 +0.3
        if Path(behavior1.resource).suffix == Path(behavior2.resource).suffix:
            score += 0.3

        # 时间相近 +0.2
        time_diff = abs(behavior1.timestamp - behavior2.timestamp)
        if time_diff < 3600:  # 1小时内
            score += 0.2 * (1 - time_diff / 3600)
        elif behavior1.hour == behavior2.hour:
            score += 0.1  # 同一小时

        # 星期几相同 +0.1
        if behavior1.weekday == behavior2.weekday:
            score += 0.1

        return min(score, 1.0)

    def _load_data(self) -> None:
        """加载数据"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                self.behaviors = [
                    UserBehavior.from_dict(b) for b in data.get("behaviors", [])
                ]

                self.patterns = data.get("patterns", {})

                main_logger.info(f"用户行为数据加载完成: {len(self.behaviors)} 条记录")

        except Exception as e:
            main_logger.error(f"加载用户行为数据失败: {e}")
            self.behaviors = []
            self.patterns = {}

    def _save_data(self) -> None:
        """保存数据"""
        try:
            data = {
                "user_id": self.user_id,
                "behaviors": [b.to_dict() for b in self.behaviors],
                "patterns": self.patterns,
                "last_updated": time.time()
            }

            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)

            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            main_logger.debug(f"用户行为数据已保存: {len(self.behaviors)} 条记录")

        except Exception as e:
            main_logger.error(f"保存用户行为数据失败: {e}")

    def cleanup_old_data(self, max_age_days: int = 90) -> int:
        """
        清理过期数据

        Args:
            max_age_days: 最大保留天数

        Returns:
            清理的记录数量
        """
        cutoff_time = time.time() - (max_age_days * 24 * 60 * 60)
        old_count = len(self.behaviors)

        self.behaviors = [b for b in self.behaviors if b.timestamp > cutoff_time]

        cleaned_count = old_count - len(self.behaviors)
        if cleaned_count > 0:
            self._save_data()
            main_logger.info(f"清理过期用户行为数据: {cleaned_count} 条")

        return cleaned_count


class UserPreferenceLearner:
    """用户偏好学习器"""

    def __init__(self, user_id: str, data_file: Optional[str] = None):
        """
        初始化偏好学习器

        Args:
            user_id: 用户ID
            data_file: 数据文件路径
        """
        self.user_id = user_id
        self.feedback_history: List[Dict[str, Any]] = []
        self.preferences: Dict[str, float] = {}

        # 数据文件路径
        if data_file is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "learning")
            os.makedirs(data_dir, exist_ok=True)
            data_file = os.path.join(data_dir, f"{user_id}_preferences.json")

        self.data_file = data_file

        # 加载历史数据
        self._load_data()

        main_logger.info(f"用户偏好学习器初始化完成: {user_id}")

    def record_feedback(self, action: str, result: str, score: float,
                       context: Optional[Dict[str, Any]] = None) -> None:
        """
        记录用户反馈

        Args:
            action: 动作名称
            result: 结果（accepted/rejected/modified）
            score: 评分（0.0-1.0）
            context: 上下文信息
        """
        feedback = {
            "action": action,
            "result": result,
            "score": score,
            "context": context or {},
            "timestamp": time.time()
        }

        self.feedback_history.append(feedback)

        # 限制历史记录数量
        if len(self.feedback_history) > 1000:
            self.feedback_history = self.feedback_history[-1000:]

        # 重新学习偏好
        self.learn_preferences()

        main_logger.debug(f"用户反馈已记录: {action} - {result} ({score})")

    def learn_preferences(self) -> Dict[str, float]:
        """
        学习用户偏好

        Returns:
            偏好分数字典
        """
        if len(self.feedback_history) < 5:
            return self.preferences

        # 计算每个动作的平均分数和接受率
        action_stats = defaultdict(list)

        for feedback in self.feedback_history[-200:]:  # 使用最近200条反馈
            action = feedback["action"]
            score = feedback["score"]
            result = feedback["result"]

            # 接受的结果加分
            if result == "accepted":
                score = min(score + 0.2, 1.0)
            elif result == "rejected":
                score = max(score - 0.3, 0.0)

            action_stats[action].append(score)

        # 计算偏好分数
        new_preferences = {}
        for action, scores in action_stats.items():
            if len(scores) >= 3:  # 至少需要3次反馈
                avg_score = statistics.mean(scores)
                # 考虑反馈次数（更多反馈=更可信）
                confidence = min(len(scores) / 10, 1.0)
                preference_score = avg_score * confidence
                new_preferences[action] = round(preference_score, 3)

        self.preferences = new_preferences
        self._save_data()

        main_logger.info(f"用户偏好学习完成: {len(new_preferences)} 个偏好项")
        return self.preferences.copy()

    def get_preference_score(self, action: str) -> float:
        """
        获取动作的偏好分数

        Args:
            action: 动作名称

        Returns:
            偏好分数（0.0-1.0）
        """
        return self.preferences.get(action, 0.5)  # 默认中性偏好

    def get_recommended_actions(self, available_actions: List[str],
                              top_n: int = 5) -> List[Tuple[str, float]]:
        """
        获取推荐动作

        Args:
            available_actions: 可用的动作列表
            top_n: 返回前N个推荐

        Returns:
            推荐动作和分数的列表
        """
        recommendations = []

        for action in available_actions:
            score = self.get_preference_score(action)
            recommendations.append((action, score))

        # 按分数排序
        recommendations.sort(key=lambda x: x[1], reverse=True)

        return recommendations[:top_n]

    def _load_data(self) -> None:
        """加载数据"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                self.feedback_history = data.get("feedback_history", [])
                self.preferences = data.get("preferences", {})

                main_logger.info(f"用户偏好数据加载完成: {len(self.feedback_history)} 条反馈")

        except Exception as e:
            main_logger.error(f"加载用户偏好数据失败: {e}")
            self.feedback_history = []
            self.preferences = {}

    def _save_data(self) -> None:
        """保存数据"""
        try:
            data = {
                "user_id": self.user_id,
                "feedback_history": self.feedback_history,
                "preferences": self.preferences,
                "last_updated": time.time()
            }

            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)

            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            main_logger.debug("用户偏好数据已保存")

        except Exception as e:
            main_logger.error(f"保存用户偏好数据失败: {e}")


class BehaviorPredictor:
    """行为预测器"""

    def __init__(self, user_id: str, data_file: Optional[str] = None):
        """
        初始化行为预测器

        Args:
            user_id: 用户ID
            data_file: 数据文件路径
        """
        self.user_id = user_id
        self.historical_behaviors: List[Dict[str, Any]] = []

        # 数据文件路径
        if data_file is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "learning")
            os.makedirs(data_dir, exist_ok=True)
            data_file = os.path.join(data_dir, f"{user_id}_predictions.json")

        self.data_file = data_file

        # 加载历史数据
        self._load_data()

        main_logger.info(f"行为预测器初始化完成: {user_id}")

    def add_historical_behavior(self, action: str, resource: str,
                              timestamp: float, context: Optional[Dict[str, Any]] = None) -> None:
        """
        添加历史行为数据

        Args:
            action: 动作
            resource: 资源
            timestamp: 时间戳
            context: 上下文信息
        """
        behavior = {
            "action": action,
            "resource": resource,
            "timestamp": timestamp,
            "hour": datetime.fromtimestamp(timestamp).hour,
            "weekday": datetime.fromtimestamp(timestamp).weekday(),
            "context": context or {},
            "weight": 1.0  # 用于时间衰减
        }

        self.historical_behaviors.append(behavior)

        # 限制历史记录数量
        if len(self.historical_behaviors) > 5000:
            self.historical_behaviors = self.historical_behaviors[-5000:]

        # 应用时间衰减
        self._apply_time_decay()

        main_logger.debug(f"历史行为已添加: {action}")

    def predict_next_actions(self, current_time: Optional[float] = None,
                           context: Optional[Dict[str, Any]] = None,
                           top_n: int = 5) -> List[Dict[str, Any]]:
        """
        预测下一次可能的行为

        Args:
            current_time: 当前时间戳
            context: 当前上下文
            top_n: 返回前N个预测

        Returns:
            预测结果列表
        """
        if len(self.historical_behaviors) < 10:
            return []

        current_time = current_time or time.time()
        current_dt = datetime.fromtimestamp(current_time)
        current_hour = current_dt.hour
        current_weekday = current_dt.weekday()
        context = context or {}

        predictions = []

        # 分析历史模式
        action_scores = defaultdict(float)
        action_contexts = defaultdict(list)

        for behavior in self.historical_behaviors[-1000:]:  # 使用最近1000条记录
            score = behavior["weight"]

            # 时间相似度
            hour_diff = abs(behavior["hour"] - current_hour)
            if hour_diff <= 2:  # 2小时内
                score *= (1.0 - hour_diff / 3)
            else:
                score *= 0.3  # 时间差异大时降低权重

            # 星期相似度
            if behavior["weekday"] == current_weekday:
                score *= 1.2
            elif abs(behavior["weekday"] - current_weekday) == 1:  # 相邻两天
                score *= 0.8

            # 上下文相似度
            behavior_context = behavior.get("context", {})
            context_match = 0
            for key, value in context.items():
                if behavior_context.get(key) == value:
                    context_match += 1

            if context_match > 0:
                score *= (1.0 + context_match * 0.1)

            action_scores[behavior["action"]] += score
            action_contexts[behavior["action"]].append(behavior["resource"])

        # 生成预测结果
        for action, score in sorted(action_scores.items(), key=lambda x: x[1], reverse=True)[:top_n]:
            # 计算置信度
            max_score = max(action_scores.values())
            confidence = min(score / max_score, 1.0) if max_score > 0 else 0.5

            # 预测的资源（基于历史最常出现的）
            common_resources = Counter(action_contexts[action])
            predicted_resource = common_resources.most_common(1)[0][0] if common_resources else "unknown"

            predictions.append({
                "action": action,
                "resource": predicted_resource,
                "confidence": round(confidence, 2),
                "score": round(score, 2),
                "expected_time": current_time + 300  # 5分钟后
            })

        main_logger.info(f"行为预测完成: {len(predictions)} 个预测结果")
        return predictions

    def generate_recommendations(self, behavior_analyzer: UserBehaviorAnalyzer,
                               context: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        生成个性化推荐

        Args:
            behavior_analyzer: 行为分析器
            context: 当前上下文

        Returns:
            推荐列表
        """
        recommendations = []
        patterns = behavior_analyzer.patterns

        if not patterns or patterns.get("insufficient_data"):
            return recommendations

        # 基于时间模式的推荐
        current_hour = datetime.now().hour
        preferred_times = patterns.get("preferred_times", {})

        if current_hour in preferred_times:
            recommendations.append({
                "type": "time_based",
                "action": "suggest_frequent_activities",
                "reason": f"这是您最活跃的时间段之一（{current_hour}:00）",
                "confidence": 0.8,
                "details": {"preferred_hour": current_hour, "activity_count": preferred_times[current_hour]}
            })

        # 基于资源偏好的推荐
        resource_prefs = patterns.get("resource_preferences", {})
        if resource_prefs:
            top_resource = max(resource_prefs.items(), key=lambda x: x[1])
            recommendations.append({
                "type": "resource_based",
                "action": "suggest_file_operations",
                "reason": f"您经常处理 {top_resource[0]} 类型的文件",
                "confidence": 0.7,
                "details": {"preferred_type": top_resource[0], "usage_count": top_resource[1]}
            })

        # 基于动作模式的推荐
        action_dist = patterns.get("action_distribution", {})
        if action_dist:
            top_action = max(action_dist.items(), key=lambda x: x[1])
            recommendations.append({
                "type": "action_based",
                "action": f"suggest_{top_action[0]}",
                "reason": f"您最常用的操作是 {top_action[0]}",
                "confidence": 0.6,
                "details": {"frequent_action": top_action[0], "usage_count": top_action[1]}
            })

        main_logger.info(f"个性化推荐生成完成: {len(recommendations)} 条推荐")
        return recommendations

    def _apply_time_decay(self) -> None:
        """应用时间衰减"""
        current_time = time.time()

        for behavior in self.historical_behaviors:
            time_diff_days = (current_time - behavior["timestamp"]) / (24 * 60 * 60)

            # 时间衰减因子（越新的行为权重越高）
            if time_diff_days < 1:  # 1天内
                decay_factor = 1.0
            elif time_diff_days < 7:  # 1周内
                decay_factor = 0.8
            elif time_diff_days < 30:  # 1月内
                decay_factor = 0.6
            else:  # 更久
                decay_factor = 0.3

            behavior["weight"] = decay_factor

    def _load_data(self) -> None:
        """加载数据"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                self.historical_behaviors = data.get("behaviors", [])

                main_logger.info(f"预测数据加载完成: {len(self.historical_behaviors)} 条记录")

        except Exception as e:
            main_logger.error(f"加载预测数据失败: {e}")
            self.historical_behaviors = []

    def _save_data(self) -> None:
        """保存数据"""
        try:
            data = {
                "user_id": self.user_id,
                "behaviors": self.historical_behaviors,
                "last_updated": time.time()
            }

            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)

            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            main_logger.debug("预测数据已保存")

        except Exception as e:
            main_logger.error(f"保存预测数据失败: {e}")


# 全局学习实例（为简化，在实际应用中应该为每个用户创建独立的实例）
behavior_analyzer = UserBehaviorAnalyzer("default_user")
preference_learner = UserPreferenceLearner("default_user")
behavior_predictor = BehaviorPredictor("default_user")