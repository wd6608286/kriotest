package com.bos.model;

/**
 * 分录子表VO（EntryProp类型）
 */
public class EntrySubTableVO {
    // 子表标识名称
    private String subTableName;
    // 子表中文名称
    private String subTableCn;

    public String getSubTableName() {
        return subTableName;
    }

    public void setSubTableName(String subTableName) {
        this.subTableName = subTableName;
    }

    public String getSubTableCn() {
        return subTableCn;
    }

    public void setSubTableCn(String subTableCn) {
        this.subTableCn = subTableCn;
    }
}