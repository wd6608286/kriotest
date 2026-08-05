package com.bos.model;

/**
 * 主表字段VO：t_fa_card_fin 数据库字段信息
 */
public class MainFieldVO {
    // 数据库字段别名
    private String dbField;
    // 实体内部属性名
    private String innerName;
    // 属性类型：TextProp/DecimalProp/BasedataProp...
    private String propType;
    // 中文字段注释
    private String cnComment;

    public String getDbField() {
        return dbField;
    }

    public void setDbField(String dbField) {
        this.dbField = dbField;
    }

    public String getInnerName() {
        return innerName;
    }

    public void setInnerName(String innerName) {
        this.innerName = innerName;
    }

    public String getPropType() {
        return propType;
    }

    public void setPropType(String propType) {
        this.propType = propType;
    }

    public String getCnComment() {
        return cnComment;
    }

    public void setCnComment(String cnComment) {
        this.cnComment = cnComment;
    }
}