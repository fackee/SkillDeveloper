# duplex双工稳定性数据分析

通过读取es数据，对双工稳定性数据进行统计分析。

# es数据

- 集群：wpt_sfai_default

## session索引

会话表，存储会话数据，结构如下：

```
{
    "mappings": {
        "properties": {
            "bizId": {
                "type": "keyword"
            },
            "content": {
                "type": "text"
            },
            "context": {
                "properties": {
                    "bizId": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "clientId": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "clientType": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "cost-apikey": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "cost-billedinputtokens": {
                        "type": "long"
                    },
                    "cost-cachecreationinputtokens": {
                        "type": "long"
                    },
                    "cost-cachereadinputtokens": {
                        "type": "long"
                    },
                    "cost-inputtokens": {
                        "type": "long"
                    },
                    "cost-outputtokens": {
                        "type": "long"
                    },
                    "finish_reason": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "finish_reason_code": {
                        "type": "long"
                    },
                    "misId": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "model_name": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-agent-agentid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-biz-bizid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-channel-source": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-custom-duplex_start_time": {
                        "type": "long"
                    },
                    "sf-custom-interrupt_url": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-custom-mtrace_id": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-session-sandboxid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-session-sessionid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-user-misid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    }
                }
            },
            "createdAt": {
                "type": "long"
            },
            "errorCode": {
                "type": "long"
            },
            "errorDetail": {
                "properties": {
                    "code": {
                        "type": "long"
                    },
                    "detail": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "name": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    }
                }
            },
            "id": {
                "type": "keyword"
            },
            "isDelete": {
                "type": "long"
            },
            "msgId": {
                "type": "keyword"
            },
            "processingTime": {
                "type": "long"
            },
            "reactId": {
                "type": "keyword"
            },
            "receiver": {
                "type": "keyword"
            },
            "receiverRole": {
                "type": "keyword"
            },
            "sender": {
                "type": "keyword"
            },
            "senderRole": {
                "type": "keyword"
            },
            "seq": {
                "type": "long"
            },
            "sessionCreator": {
                "type": "keyword"
            },
            "sessionId": {
                "type": "keyword"
            },
            "status": {
                "type": "keyword"
            },
            "traceId": {
                "type": "keyword"
            },
            "updatedAt": {
                "type": "long"
            }
        }
    }
}
```

## react索引

react表，存储大模型react记录，用户发起的一次对话，即开启一次大模型react，结构如下：
```
{
    "mappings": {
        "properties": {
            "bizId": {
                "type": "keyword"
            },
            "createdAt": {
                "type": "long"
            },
            "errorCode": {
                "type": "long"
            },
            "errorDetail": {
                "properties": {
                    "code": {
                        "type": "long"
                    },
                    "detail": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "name": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    }
                }
            },
            "heartbeat": {
                "type": "long"
            },
            "host": {
                "type": "keyword"
            },
            "id": {
                "type": "keyword"
            },
            "isDelete": {
                "type": "long"
            },
            "sessionCreator": {
                "type": "keyword"
            },
            "sessionId": {
                "type": "keyword"
            },
            "status": {
                "type": "keyword"
            },
            "summary": {
                "type": "text"
            },
            "traceId": {
                "type": "keyword"
            },
            "updatedAt": {
                "type": "long"
            }
        }
    }
}
```

## message索引

消息表，用户&大模型消息最小单元，存储每一条记录，结构如下：

```
{
    "mappings": {
        "properties": {
            "bizId": {
                "type": "keyword"
            },
            "content": {
                "type": "text"
            },
            "context": {
                "properties": {
                    "bizId": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "clientId": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "clientType": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "cost-apikey": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "cost-billedinputtokens": {
                        "type": "long"
                    },
                    "cost-cachecreationinputtokens": {
                        "type": "long"
                    },
                    "cost-cachereadinputtokens": {
                        "type": "long"
                    },
                    "cost-inputtokens": {
                        "type": "long"
                    },
                    "cost-outputtokens": {
                        "type": "long"
                    },
                    "finish_reason": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "finish_reason_code": {
                        "type": "long"
                    },
                    "misId": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "model_name": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-agent-agentid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-biz-bizid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-channel-source": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-custom-duplex_start_time": {
                        "type": "long"
                    },
                    "sf-custom-interrupt_url": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-custom-mtrace_id": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-session-sandboxid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-session-sessionid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "sf-user-misid": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    }
                }
            },
            "createdAt": {
                "type": "long"
            },
            "errorCode": {
                "type": "long"
            },
            "errorDetail": {
                "properties": {
                    "code": {
                        "type": "long"
                    },
                    "detail": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    },
                    "name": {
                        "type": "text",
                        "fields": {
                            "keyword": {
                                "type": "keyword",
                                "ignore_above": 256
                            }
                        }
                    }
                }
            },
            "id": {
                "type": "keyword"
            },
            "isDelete": {
                "type": "long"
            },
            "msgId": {
                "type": "keyword"
            },
            "processingTime": {
                "type": "long"
            },
            "reactId": {
                "type": "keyword"
            },
            "receiver": {
                "type": "keyword"
            },
            "receiverRole": {
                "type": "keyword"
            },
            "sender": {
                "type": "keyword"
            },
            "senderRole": {
                "type": "keyword"
            },
            "seq": {
                "type": "long"
            },
            "sessionCreator": {
                "type": "keyword"
            },
            "sessionId": {
                "type": "keyword"
            },
            "status": {
                "type": "keyword"
            },
            "traceId": {
                "type": "keyword"
            },
            "updatedAt": {
                "type": "long"
            }
        }
    }
}
```

# 稳定性统计分析

主要是按照不同的维度，统计react表，根据状态，错误码，错误详情进行统计分析。

status状态枚举：init / pending / processing / interrupted / complete / error / merged
error_code：错误码，status=error 时填写
error_detail：阻断错误详情