import re
import random
import string
from datetime import datetime, timedelta
import json

class VariableResolver:
    """变量解析器，用于处理${var}和内置函数"""
    
    def __init__(self, variables=None):
        """初始化变量解析器
        
        Args:
            variables: 初始变量字典
        """
        self.variables = variables or {}
        # 内置函数映射
        self.builtin_functions = {
            '__random_plate': self._random_plate,
            '__random_string': self._random_string,
            '__random_int': self._random_int,
            '__random_email': self._random_email,
            '__current_time': self._current_time,
            '__timestamp': self._timestamp
        }
        # 正则表达式
        self.var_pattern = re.compile(r'\$\{([a-zA-Z0-9_]+)\}')
        self.func_pattern = re.compile(r'\{__([a-zA-Z0-9_]+)\((.*?)\)\}')
    
    def _random_plate(self, *args):
        """生成随机车牌号"""
        provinces = ['京', '沪', '粤', '苏', '浙', '鲁', '豫', '川', '湘', '闽']
        province = random.choice(provinces)
        letters = random.choice(string.ascii_uppercase)
        numbers = ''.join(random.choices(string.digits, k=5))
        return f"{province}{letters}{numbers}"
    
    def _random_string(self, length='8'):
        """生成随机字符串
        
        Args:
            length: 字符串长度，默认为8
        """
        try:
            length = int(length)
        except ValueError:
            length = 8
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
    
    def _random_int(self, min_val='0', max_val='100'):
        """生成随机整数
        
        Args:
            min_val: 最小值，默认为0
            max_val: 最大值，默认为100
        """
        try:
            min_val = int(min_val)
            max_val = int(max_val)
        except ValueError:
            min_val, max_val = 0, 100
        return str(random.randint(min(min_val, max_val), max(min_val, max_val)))
    
    def _random_email(self, domain='example.com'):
        """生成随机邮箱
        
        Args:
            domain: 邮箱域名，默认为example.com
        """
        username = self._random_string('10')
        return f"{username}@{domain}"
    
    def _current_time(self, format='%Y-%m-%d %H:%M:%S'):
        """获取当前时间
        
        Args:
            format: 时间格式，默认为%Y-%m-%d %H:%M:%S
        """
        return datetime.now().strftime(format)
    
    def _timestamp(self):
        """获取当前时间戳"""
        return str(int(datetime.now().timestamp()))
    
    def resolve(self, text):
        """解析文本中的变量和内置函数
        
        Args:
            text: 待解析的文本
        
        Returns:
            解析后的文本
        """
        if not isinstance(text, str):
            return text
        
        # 先处理内置函数
        def func_replacer(match):
            func_name = match.group(1)
            args = match.group(2).split(',') if match.group(2) else []
            args = [arg.strip() for arg in args if arg.strip()]
            
            if func_name in self.builtin_functions:
                try:
                    return self.builtin_functions[func_name](*args)
                except Exception as e:
                    return match.group(0)  # 函数执行失败，返回原值
            return match.group(0)  # 未知函数，返回原值
        
        text = self.func_pattern.sub(func_replacer, text)
        
        # 再处理变量
        def var_replacer(match):
            var_name = match.group(1)
            return str(self.variables.get(var_name, match.group(0)))
        
        text = self.var_pattern.sub(var_replacer, text)
        
        return text
    
    def resolve_dict(self, data):
        """递归解析字典中的所有字符串值
        
        Args:
            data: 待解析的字典或列表
        
        Returns:
            解析后的字典或列表
        """
        if isinstance(data, dict):
            return {key: self.resolve_dict(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self.resolve_dict(item) for item in data]
        elif isinstance(data, str):
            return self.resolve(data)
        else:
            return data
    
    def add_variable(self, name, value):
        """添加变量
        
        Args:
            name: 变量名
            value: 变量值
        """
        self.variables[name] = value
    
    def add_variables(self, variables):
        """批量添加变量
        
        Args:
            variables: 变量字典
        """
        self.variables.update(variables)
    
    def get_variables(self):
        """获取当前变量字典
        
        Returns:
            变量字典
        """
        return self.variables.copy()
