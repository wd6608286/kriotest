package com.bos.util;

import com.alibaba.fastjson2.JSON;
import com.alibaba.fastjson2.JSONArray;
import com.alibaba.fastjson2.JSONObject;
import com.bos.model.EntrySubTableVO;
import com.bos.model.MainFieldVO;
import com.bos.model.ParseResult;
import java.util.ArrayList;
import java.util.List;

/**
 * BOS实体JSON解析工具
 * 入参：完整JSON字符串
 * 返回：ParseResult 包含主表字段、分录子表两个列表
 */
public class BosJsonParseUtil {

    /**
     * 解析财务卡片实体 T_FA_CARD_FIN
     * @param jsonStr BOS实体完整JSON文本
     * @return ParseResult 主表字段列表 + 分录子表列表
     */
    public static ParseResult parseTfaCardFin(String jsonStr) {
        ParseResult result = new ParseResult();
        List<MainFieldVO> mainFieldList = new ArrayList<>();
        List<EntrySubTableVO> subTableList = new ArrayList<>();
        result.setMainFieldList(mainFieldList);
        result.setSubTableList(subTableList);

        // 空字符串直接返回空集合
        if (jsonStr == null || jsonStr.trim().length() == 0) {
            return result;
        }

        JSONObject rootObj;
        try {
            rootObj = JSON.parseObject(jsonStr);
        } catch (Exception e) {
            // JSON格式异常，返回空列表
            return result;
        }

        JSONArray propArr = rootObj.getJSONArray("Properties");
        if (propArr == null || propArr.size() == 0) {
            return result;
        }

        for (int i = 0; i < propArr.size(); i++) {
            JSONObject prop = propArr.getJSONObject(i);
            String propType = prop.getString("_Type_");

            // 1. 分录子表单独收集
            if ("EntryProp".equals(propType)) {
                EntrySubTableVO subVo = new EntrySubTableVO();
                subVo.setSubTableName(prop.getString("Name"));
                JSONObject displayName = prop.getJSONObject("DisplayName");
                if (displayName != null) {
                    subVo.setSubTableCn(displayName.getString("zh_CN"));
                }
                subTableList.add(subVo);
                continue;
            }

            // 2. 关联子实体LinkEntryProp 跳过
            if ("LinkEntryProp".equals(propType)) {
                continue;
            }

            // 3. DbIgnore=true 前端计算字段，不存入数据库，过滤
            Boolean dbIgnore = prop.getBoolean("DbIgnore");
            if (Boolean.TRUE.equals(dbIgnore)) {
                continue;
            }

            // 组装主表字段信息
            MainFieldVO fieldVo = new MainFieldVO();
            fieldVo.setPropType(propType);
            fieldVo.setInnerName(prop.getString("Name"));

            // 数据库字段别名
            String alias = prop.getString("Alias");
            if (alias == null || alias.trim().isEmpty()) {
                fieldVo.setDbField("主键ID(无Alias)");
            } else {
                fieldVo.setDbField(alias);
            }

            // 中文注释
            JSONObject displayName = prop.getJSONObject("DisplayName");
            String cnComment = "无备注";
            if (displayName != null) {
                cnComment = displayName.getString("zh_CN");
            }
            fieldVo.setCnComment(cnComment);

            mainFieldList.add(fieldVo);
        }
        return result;
    }

    // 测试入口
    public static void main(String[] args) {
        // 此处替换为你的完整JSON字符串
        String jsonText = "粘贴111.json内CDATA的全部JSON内容";
        ParseResult parseResult = parseTfaCardFin(jsonText);

        // 获取主表字段列表
        List<MainFieldVO> fields = parseResult.getMainFieldList();
        // 获取分录子表列表
        List<EntrySubTableVO> subTables = parseResult.getSubTableList();

        // 简单打印测试
        System.out.println("主表字段总数：" + fields.size());
        System.out.println("子表总数：" + subTables.size());
        for (MainFieldVO f : fields) {
            System.out.println(f.getDbField() + " | " + f.getCnComment());
        }
    }
}