// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Wallet {
    address public owner = msg.sender;

    function withdrawAll(address payable to) external {
        require(msg.sender == owner, "not owner");
        to.transfer(address(this).balance);
    }
}
