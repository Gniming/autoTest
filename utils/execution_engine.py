import requests
import json
from datetime import datetime
from models import db, Task, TestCase, CaseStep, RequestData, Extract, AssertRule, Env
from utils.variable_resolver import VariableResolver
from utils.extractor import Extractor
from utils.assertor import Assertor
import logging

logger = logging.getLogger(__name__)

class ExecutionEngine:
    """执行引擎，负责执行测试用例"""
    
    def __init__(self, task_id):
        """初始化执行引擎
        
        Args:
            task_id: 任务ID
        """
        self.task_id = task_id
        self.task = Task.query.get(task_id)
        if not self.task:
            raise ValueError(f"Task {task_id} not found")
        
        self.test_case = TestCase.query.get(self.task.case_id)
        self.env = Env.query.get(self.task.env_id)
        
        # 初始化变量解析器
        self.variables = {}
        if self.task.variables:
            try:
                self.variables = json.loads(self.task.variables)
            except json.JSONDecodeError:
                logger.warning(f"Invalid variables format for task {task_id}")
        self.variable_resolver = VariableResolver(self.variables)
        
        # 初始化提取器和断言器
        self.extractor = Extractor()
        self.assertor = Assertor()
        
        # 执行日志
        self.log = {
            'task_id': task_id,
            'case_name': self.test_case.name,
            'env_name': self.env.name,
            'start_time': datetime.utcnow().isoformat(),
            'steps': []
        }
        
        self.pass_count = 0
        self.fail_count = 0
    
    def _get_step_config(self, step_id):
        """获取步骤配置
        
        Args:
            step_id: 步骤ID
        
        Returns:
            步骤配置对象
        """
        # 先找特定环境配置，如果没有再找默认配置
        config = RequestData.query.filter_by(step_id=step_id, env_id=self.task.env_id).first()
        if not config:
            config = RequestData.query.filter_by(step_id=step_id, env_id=None).first()
        return config
    
    def _resolve_config(self, config):
        """解析配置中的变量和函数
        
        Args:
            config: 步骤配置对象
        
        Returns:
            解析后的配置字典
        """
        # 解析请求头
        headers = {}
        if config.headers:
            try:
                headers = json.loads(config.headers)
                headers = self.variable_resolver.resolve_dict(headers)
            except json.JSONDecodeError:
                logger.warning(f"Invalid headers format for step {config.step_id}")
        
        # 解析查询参数
        params = {}
        if config.params:
            try:
                params = json.loads(config.params)
                params = self.variable_resolver.resolve_dict(params)
            except json.JSONDecodeError:
                logger.warning(f"Invalid params format for step {config.step_id}")
        
        # 解析请求体
        data = {}
        if config.data:
            try:
                data = json.loads(config.data)
                data = self.variable_resolver.resolve_dict(data)
            except json.JSONDecodeError:
                logger.warning(f"Invalid data format for step {config.step_id}")
        
        # 获取提取规则
        extract_rules = Extract.query.filter_by(step_id=config.step_id, env_id=self.task.env_id).all()
        if not extract_rules:
            extract_rules = Extract.query.filter_by(step_id=config.step_id, env_id=None).all()
        
        # 转换提取规则为旧格式
        extracts = []
        for rule in extract_rules:
            extracts.append({
                'var_name': rule.var_name,
                'expression': rule.expression,
                'scope': rule.scope
            })
        
        # 获取断言规则
        assert_rules = AssertRule.query.filter_by(step_id=config.step_id, env_id=self.task.env_id).all()
        if not assert_rules:
            assert_rules = AssertRule.query.filter_by(step_id=config.step_id, env_id=None).all()
        
        # 转换断言规则为旧格式
        asserts = []
        for rule in assert_rules:
            asserts.append({
                'type': rule.assert_type,
                'expect_value': rule.expect_value,
                'actual_source': rule.actual_source,
                'description': rule.description
            })
        
        return {
            'method': 'GET',  # 默认方法
            'path': '',  # 默认路径
            'headers': headers,
            'params': params,
            'data': data,
            'timeout': config.timeout,
            'extracts': json.dumps(extracts),
            'asserts': json.dumps(asserts)
        }
    
    def _send_request(self, step, config):
        """发送HTTP请求
        
        Args:
            step: 步骤对象
            config: 解析后的配置字典
        
        Returns:
            请求结果字典
        """
        url = f"{self.env.base_url}{config['path']}"
        method = config['method']
        headers = config['headers']
        params = config['params']
        data = config['data']
        timeout = config['timeout']
        
        step_log = {
            'step_id': step.id,
            'step_name': step.name,
            'step_type': step.step_type,
            'method': method,
            'url': url,
            'status': 'pending',
            'start_time': datetime.utcnow().isoformat()
        }
        
        try:
            # 发送请求
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=data,
                timeout=timeout
            )
            
            # 记录响应
            step_log['end_time'] = datetime.utcnow().isoformat()
            step_log['status_code'] = response.status_code
            step_log['response_time'] = response.elapsed.total_seconds()
            
            # 尝试解析响应为JSON
            try:
                step_log['response_body'] = response.json()
            except json.JSONDecodeError:
                step_log['response_body'] = response.text
            
            step_log['headers'] = dict(response.headers)
            
            # 提取变量
            extracts = []
            if config.extracts:
                try:
                    extract_rules = json.loads(config.extracts)
                    extracts = self.extractor.extract(step_log['response_body'], extract_rules)
                    # 添加到变量字典
                    for extract in extracts:
                        if extract['success']:
                            self.variable_resolver.add_variable(extract['var_name'], extract['value'])
                except json.JSONDecodeError:
                    logger.warning(f"Invalid extracts format for step {step.id}")
            step_log['extracts'] = extracts
            
            # 执行断言
            asserts = []
            pass_asserts = 0
            if config.asserts:
                try:
                    assert_rules = json.loads(config.asserts)
                    asserts, pass_asserts = self.assertor.assert_response(
                        response, 
                        step_log['response_body'], 
                        assert_rules
                    )
                except json.JSONDecodeError:
                    logger.warning(f"Invalid asserts format for step {step.id}")
            step_log['asserts'] = asserts
            
            # 判断步骤是否通过
            if pass_asserts == len(asserts):
                step_log['status'] = 'success'
                self.pass_count += 1
            else:
                step_log['status'] = 'failed'
                self.fail_count += 1
            
        except Exception as e:
            step_log['end_time'] = datetime.utcnow().isoformat()
            step_log['status'] = 'failed'
            step_log['error'] = str(e)
            self.fail_count += 1
        
        self.log['steps'].append(step_log)
        return step_log
    
    def run(self):
        """执行测试用例
        
        Returns:
            执行结果字典
        """
        logger.info(f"Starting execution of task {self.task_id}")
        
        try:
            # 遍历所有启用的步骤
            for step in sorted(self.test_case.steps, key=lambda x: x.sort):
                if not step.enabled:
                    continue
                
                if step.step_type == 'request':
                    config = self._get_step_config(step.id)
                    if config:
                        resolved_config = self._resolve_config(config)
                        self._send_request(step, resolved_config)
                    else:
                        # 无配置，跳过
                        step_log = {
                            'step_id': step.id,
                            'step_name': step.name,
                            'step_type': step.step_type,
                            'status': 'skipped',
                            'start_time': datetime.utcnow().isoformat(),
                            'end_time': datetime.utcnow().isoformat(),
                            'error': 'No configuration found'
                        }
                        self.log['steps'].append(step_log)
                        self.fail_count += 1
                elif step.step_type == 'wait':
                    # TODO: 实现等待步骤
                    step_log = {
                        'step_id': step.id,
                        'step_name': step.name,
                        'step_type': step.step_type,
                        'status': 'success',
                        'start_time': datetime.utcnow().isoformat(),
                        'end_time': datetime.utcnow().isoformat()
                    }
                    self.log['steps'].append(step_log)
                    self.pass_count += 1
                elif step.step_type == 'script':
                    # TODO: 实现脚本步骤
                    step_log = {
                        'step_id': step.id,
                        'step_name': step.name,
                        'step_type': step.step_type,
                        'status': 'success',
                        'start_time': datetime.utcnow().isoformat(),
                        'end_time': datetime.utcnow().isoformat()
                    }
                    self.log['steps'].append(step_log)
                    self.pass_count += 1
            
            self.log['end_time'] = datetime.utcnow().isoformat()
            self.log['duration'] = (datetime.fromisoformat(self.log['end_time']) - 
                                  datetime.fromisoformat(self.log['start_time'])).total_seconds()
            
            logger.info(f"Execution completed for task {self.task_id}: {self.pass_count} passed, {self.fail_count} failed")
            
            return {
                'pass_count': self.pass_count,
                'fail_count': self.fail_count,
                'log': self.log
            }
        
        except Exception as e:
            logger.error(f"Error during execution of task {self.task_id}: {str(e)}", exc_info=True)
            self.log['error'] = str(e)
            self.log['end_time'] = datetime.utcnow().isoformat()
            return {
                'pass_count': self.pass_count,
                'fail_count': self.fail_count + 1,
                'log': self.log
            }
