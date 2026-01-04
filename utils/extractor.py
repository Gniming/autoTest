import json
import re
from jsonpath_ng import parse

class Extractor:
    """变量提取器，用于从响应中提取变量"""
    
    def extract(self, response_body, extract_rules):
        """根据提取规则从响应中提取变量
        
        Args:
            response_body: 响应体
            extract_rules: 提取规则列表，格式：[{"var_name": "vehicle_id", "expression": "$.data.id"}]
        
        Returns:
            提取结果列表，每个结果包含var_name, expression, value, success, error
        """
        results = []
        
        for rule in extract_rules:
            var_name = rule.get('var_name')
            expression = rule.get('expression')
            extract_type = rule.get('type', 'jsonpath')  # 默认jsonpath
            
            result = {
                'var_name': var_name,
                'expression': expression,
                'success': False,
                'value': None,
                'error': None
            }
            
            if not var_name or not expression:
                result['error'] = 'Missing var_name or expression'
                results.append(result)
                continue
            
            try:
                if extract_type == 'jsonpath':
                    # 使用jsonpath提取
                    value = self._extract_jsonpath(response_body, expression)
                elif extract_type == 'regex':
                    # 使用正则表达式提取
                    value = self._extract_regex(response_body, expression)
                else:
                    result['error'] = f'Invalid extract type: {extract_type}'
                    results.append(result)
                    continue
                
                result['value'] = value
                result['success'] = True
            except Exception as e:
                result['error'] = str(e)
            
            results.append(result)
        
        return results
    
    def _extract_jsonpath(self, data, expression):
        """使用jsonpath从数据中提取值
        
        Args:
            data: 待提取的数据
            expression: jsonpath表达式
        
        Returns:
            提取到的值
        """
        jsonpath_expr = parse(expression)
        matches = jsonpath_expr.find(data)
        if not matches:
            return None
        
        # 如果匹配到多个结果，返回列表
        if len(matches) > 1:
            return [match.value for match in matches]
        
        return matches[0].value
    
    def _extract_regex(self, data, pattern):
        """使用正则表达式从数据中提取值
        
        Args:
            data: 待提取的数据（字符串或可转换为字符串的对象）
            pattern: 正则表达式
        
        Returns:
            提取到的值
        """
        if not isinstance(data, str):
            # 尝试转换为字符串
            data = json.dumps(data, ensure_ascii=False)
        
        matches = re.findall(pattern, data)
        if not matches:
            return None
        
        # 如果匹配到多个结果，返回列表
        if len(matches) > 1:
            return matches
        
        return matches[0]
