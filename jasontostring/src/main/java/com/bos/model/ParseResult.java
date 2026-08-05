package com.bos.model;

import java.util.List;

/**
 * 统一返回解析结果：主表字段列表 + 分录子表列表
 */
public class ParseResult {
    private List<MainFieldVO> mainFieldList;
    private List<EntrySubTableVO> subTableList;

    public List<MainFieldVO> getMainFieldList() {
        return mainFieldList;
    }

    public void setMainFieldList(List<MainFieldVO> mainFieldList) {
        this.mainFieldList = mainFieldList;
    }

    public List<EntrySubTableVO> getSubTableList() {
        return subTableList;
    }

    public void setSubTableList(List<EntrySubTableVO> subTableList) {
        this.subTableList = subTableList;
    }
}