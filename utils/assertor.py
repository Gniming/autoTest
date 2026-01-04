import json
from jsonpath_ng import parse

class Assertor:
    """断言器，用于执行断言验证"""
    
    def assert_response(self, response, response_body, assert_rules):
        """根据断言规则验证响应
        
        Args:
            response: requests.Response对象
            response_body: 响应体
            assert_rules: 断言规则列表，格式：[{"type": "status_code", "expect": "200"}]
        
        Returns:
            (断言结果列表, 通过的断言数量)
        """
        results = []
        pass_count = 0
        
        for rule in assert_rules:
            assert_type = rule.get('type')
            expect = rule.get('expect')
            actual = None
            success = False
            error = None
            
            result = {
                'type': assert_type,
                'expect': expect,
                'actual': actual,
                'success': success,
                'error': error
            }
            
            if not assert_type:
                result['error'] = 'Missing assert type'
                results.append(result)
                continue
            
            try:
                if assert_type == 'status_code':
                    # 验证状态码
                    success, actual = self._assert_status_code(response.status_code, expect)
                elif assert_type == 'jsonpath':
                    # 验证jsonpath
                    jsonpath_expr = rule.get('expression')
                    if not jsonpath_expr:
                        result['error'] = 'Missing jsonpath expression'
                        results.append(result)
                        continue
                    success, actual = self._assert_jsonpath(response_body, jsonpath_expr, expect)
                elif assert_type == 'contains':
                    # 验证响应包含指定字符串
                    success, actual = self._assert_contains(response_body, expect)
                elif assert_type == 'equals':
                    # 验证响应等于指定值
                    success, actual = self._assert_equals(response_body, expect)
                elif assert_type == 'response_time':
                    # 验证响应时间
                    success, actual = self._assert_response_time(response.elapsed.total_seconds(), expect)
                elif assert_type == 'header':
                    # 验证响应头
                    header_name = rule.get('header')
                    if not header_name:
                        result['error'] = 'Missing header name'
                        results.append(result)
                        continue
                    success, actual = self._assert_header(response.headers, header_name, expect)
                else:
                    result['error'] = f'Invalid assert type: {assert_type}'
                    results.append(result)
                    continue
                
                result['success'] = success
                result['actual'] = actual
                
                if success:
                    pass_count += 1
            except Exception as e:
                result['error'] = str(e)
                result['success'] = False
            
            results.append(result)
        
        return results, pass_count
    
    def _assert_status_code(self, actual, expect):
        """验证状态码
        
        Args:
            actual: 实际状态码
            expect: 期望状态码
        
        Returns:
            (success, actual)
        """
        expect = int(expect)
        return actual == expect, actual
    
    def _assert_jsonpath(self, data, expression, expect):
        """使用jsonpath验证数据
        
        Args:
            data: 待验证的数据
            expression: jsonpath表达式
            expect: 期望的值
        
        Returns:
            (success, actual)
        """
        jsonpath_expr = parse(expression)
        matches = jsonpath_expr.find(data)
        
        if not matches:
            return False, None
        
        actual = matches[0].value
        return actual == expect, actual
    
    def _assert_contains(self, actual, expect):
        """验证响应包含指定字符串
        
        Args:
            actual: 实际响应
            expect: 期望包含的字符串
        
        Returns:
            (success, actual)
        """
        if isinstance(actual, (dict, list)):
            actual_str = json.dumps(actual, ensure_ascii=False)
        else:
            actual_str = str(actual)
        
        return expect in actual_str, actual_str
    
    def _assert_equals(self, actual, expect):
        """验证响应等于指定值
        
        Args:
            actual: 实际响应
            expect: 期望的值
        
        Returns:
            (success, actual)
        """
        return actual == expect, actual
    
    def _assert_response_time(self, actual, expect):
        """验证响应时间
        
        Args:
            actual: 实际响应时间（秒）
            expect: 期望响应时间（秒）
        
        Returns:
            (success, actual)
        """
        try:
            expect = float(expect)
            return actual <= expect, actual
        except ValueError:
            return False, actual
    
    def _assert_header(self, headers, header_name, expect):
        """验证响应头
        
        Args:
            headers: 响应头字典
            header_name: 头名称
            expect: 期望的值
        
        Returns:
            (success, actual)
        """
        actual = headers.get(header_name)
        return actual == expect, actual
