# jasontostring

这是一个小型 Java 工具，用于解析 BOS 实体 JSON，并提取主表字段说明和分录子表信息。

## 功能

- 读取 JSON 文件中的 `Properties` 数组
- 过滤 `LinkEntryProp` 和 `DbIgnore=true` 字段
- 提取主表字段：数据库字段别名、实体内部名、属性类型、中文备注
- 提取分录子表：子表标识名称、中文名称

## 运行方式

```bash
mvn -f d:/work/kriotest/jasontostring/pom.xml exec:java -Dexec.args="C:/Users/jtjk-dell/Desktop/111.jason"
```

如果不传参数，默认读取：

`C:/Users/jtjk-dell/Desktop/111.jason`

## 编译与测试

```bash
mvn -f d:/work/kriotest/jasontostring/pom.xml clean test
```

## 入口类

- `com.jasontostring.Main`
- `com.bos.util.BosJsonParseUtil`
